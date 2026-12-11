import contextlib
import threading
from collections.abc import Callable
from dataclasses import dataclass
from datetime import timedelta
from io import StringIO
from typing import Any
from unittest.mock import patch

from django.core.management import call_command
from django.db import connection
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.test import APIClient, APITestCase, APITransactionTestCase

from game.models import GameRound

API = "/api/v1/"
IN_MEMORY_CHANNEL_LAYERS = {"default": {"BACKEND": "channels.layers.InMemoryChannelLayer"}}


class RecordingChannelLayer:
    """Stands in for the channel layer in room.events: keeps every broadcast instead of sending it."""

    def __init__(self) -> None:
        self.messages: list[dict[str, Any]] = []

    async def group_send(self, group: str, message: dict[str, Any]) -> None:
        self.messages.append(message)


@dataclass
class StartedGame:
    room_id: str
    code: str
    host: str
    tokens: list[str]
    players: dict[str, dict[str, Any]]  # token -> GET /player/me/
    candidates: list[str]
    voters: list[str]  # everyone who is not a candidate, the host may be one of them

    def player_id(self, token: str) -> str:
        return self.players[token]["id"]

    @property
    def non_host(self) -> str:
        return next(token for token in self.tokens if token != self.host)

    @property
    def non_host_voters(self) -> list[str]:
        return [token for token in self.voters if token != self.host]


class GameApiMixin:
    """
    Talks to the API the same way the frontend does: every call is a real HTTP request with a player token.

    Broadcasts are recorded in self.layer instead of going to Redis; read them with self.events().
    """

    def setUp(self) -> None:
        super().setUp()  # type: ignore[misc]
        self.layer = RecordingChannelLayer()
        patcher = patch("room.events.get_channel_layer", return_value=self.layer)
        patcher.start()
        self.addCleanup(patcher.stop)  # type: ignore[attr-defined]

    @staticmethod
    def seed() -> None:
        call_command("seed_roles", stdout=StringIO())
        call_command("seed_cards", stdout=StringIO())

    # ---------- HTTP ----------

    def api(self, method: str, path: str, token: str | None = None, data: Any = None) -> Response:
        headers = {"HTTP_AUTHORIZATION": f"Player {token}"} if token else {}
        client = APIClient()
        # TestCase wraps every test in a transaction, so on_commit (used by broadcast) would never fire.
        on_commit = (
            self.captureOnCommitCallbacks(execute=True)  # type: ignore[attr-defined]
            if isinstance(self, TestCase)
            else contextlib.nullcontext()
        )
        with on_commit:
            if method in ("get", "delete"):
                return getattr(client, method)(API + path, **headers)
            return getattr(client, method)(API + path, data or {}, format="json", **headers)

    def events(self) -> list[tuple[str, Any]]:
        """Broadcasts since the last call, as (event, data)."""
        events = [(message["event"], message["data"]) for message in self.layer.messages]
        self.layer.messages.clear()
        return events

    # ---------- lobby ----------

    def create_room(self, nickname: str = "host", max_players: int = 10) -> tuple[dict[str, Any], str]:
        response = self.api(
            "post",
            "room/",
            data={"room": {"name": "Test room", "max_players": max_players}, "player": {"nickname": nickname, "avatar": "a"}},
        )
        assert response.status_code == 201, response.data
        return response.data["room"], response.data["player"]["session_token"]

    def join(self, code: str, nickname: str) -> str:
        response = self.api("post", f"room/{code}/join/", data={"nickname": nickname, "avatar": "a"})
        assert response.status_code == 201, response.data
        return response.data["player"]["session_token"]

    def lobby(self, players: int, max_players: int = 10) -> tuple[str, str, list[str]]:
        """Room with `players` players, host first. Returns (room_id, code, tokens)."""
        room, host = self.create_room(max_players=max_players)
        tokens = [host] + [self.join(room["code"], f"player{i}") for i in range(players - 1)]
        return room["id"], room["code"], tokens

    def ready_all(self, tokens: list[str]) -> None:
        for token in tokens:
            response = self.api("patch", "player/ready/", token, {"is_ready": True})
            assert response.status_code == 200, response.data

    # ---------- game ----------

    def start_game(self, players: int = 5) -> StartedGame:
        room_id, code, tokens = self.lobby(players)
        self.ready_all(tokens)
        response = self.api("post", "game/start/", tokens[0])
        assert response.status_code == 201, response.data

        me = {token: self.api("get", "player/me/", token).data for token in tokens}
        candidates = [token for token in tokens if me[token]["role"]["slug"] == "kandydat"]
        voters = [token for token in tokens if token not in candidates]
        self.events()
        return StartedGame(room_id, code, tokens[0], tokens, me, candidates, voters)

    def cards(self, token: str) -> list[dict[str, Any]]:
        return self.api("get", "game/card/me/", token).data

    def pick_all(self, game: StartedGame) -> None:
        for token in game.candidates:
            response = self.api("post", f"game/card/{self.cards(token)[0]['id']}/pick/", token)
            assert response.status_code == 202, response.data

    def next_round(self, game: StartedGame) -> Response:
        return self.api("post", "game/round/start/", game.host)

    @staticmethod
    def expire_rounds(game: StartedGame) -> None:
        """Pretend the round timer ran out."""
        GameRound.objects.filter(room_id=game.room_id).update(ends_at=timezone.now() - timedelta(seconds=1))

    def play_until_voting(self, game: StartedGame) -> None:
        """Picks cards, plays every speech round and starts the voting round."""
        self.pick_all(game)
        for _ in game.candidates:
            assert self.next_round(game).status_code == 201
            self.expire_rounds(game)
        response = self.next_round(game)
        assert response.data["kind"] == "voting", response.data

    def vote(self, voter: str, candidate_id: str) -> Response:
        return self.api("post", "game/vote/", voter, {"candidate": candidate_id})

    def finish(self, game: StartedGame) -> None:
        self.expire_rounds(game)
        response = self.next_round(game)
        assert response.status_code == 201, response.data

    def results(self, token: str) -> Response:
        return self.api("get", "game/vote/result/", token)


@override_settings(CHANNEL_LAYERS=IN_MEMORY_CHANNEL_LAYERS)
class GameTestCase(GameApiMixin, APITestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.seed()


@override_settings(CHANNEL_LAYERS=IN_MEMORY_CHANNEL_LAYERS)
class GameTransactionTestCase(GameApiMixin, APITransactionTestCase):
    """For tests that need real commits: parallel requests and WebSocket consumers."""

    def setUp(self) -> None:
        super().setUp()
        self.seed()

    @staticmethod
    def in_parallel(request: Callable[[], Response], times: int = 2) -> list[int]:
        """Fires the same request from several threads at once, returns sorted status codes."""
        codes: list[int] = []
        barrier = threading.Barrier(times)

        def run() -> None:
            try:
                barrier.wait()
                codes.append(request().status_code)
            finally:
                connection.close()

        threads = [threading.Thread(target=run) for _ in range(times)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        return sorted(codes)
