from collections import Counter

from .helpers import GameTestCase


class StartGameTests(GameTestCase):
    def test_needs_five_players(self):
        _, _, tokens = self.lobby(4)
        self.ready_all(tokens)
        self.assertEqual(self.api("post", "game/start/", tokens[0]).status_code, 400)
        room = self.api("get", "room/me/", tokens[0]).data
        self.assertEqual(room["status"], "lobby")
        self.assertTrue(all(player["role"] is None for player in room["players"]))

    def test_needs_everyone_ready(self):
        _, _, tokens = self.lobby(5)
        self.ready_all(tokens[1:])
        self.assertEqual(self.api("post", "game/start/", tokens[0]).status_code, 400)

    def test_roles_and_event(self):
        _, _, tokens = self.lobby(7)
        self.ready_all(tokens)
        self.events()

        self.assertEqual(self.api("post", "game/start/", tokens[0]).status_code, 201)

        [(event, room)] = self.events()
        self.assertEqual(event, "game_started")
        self.assertEqual(room["status"], "in_game")
        # 7 players: row for 6 (2/1/3) + one extra wyborca
        roles = Counter(player["role"]["slug"] for player in room["players"])
        self.assertEqual(roles, {"kandydat": 2, "telewizja": 1, "wyborca": 4})

    def test_start_twice(self):
        game = self.start_game()
        self.assertEqual(self.api("post", "game/start/", game.host).status_code, 400)


class CardTests(GameTestCase):
    def setUp(self):
        super().setUp()
        self.game = self.start_game(7)

    def test_three_unique_cards_per_candidate(self):
        hands = [self.cards(token) for token in self.game.candidates]
        for hand in hands:
            self.assertEqual([draw["slot_idx"] for draw in hand], [0, 1, 2])
            self.assertFalse(any(draw["is_picked"] for draw in hand))
        card_ids = [draw["card"]["id"] for hand in hands for draw in hand]
        self.assertEqual(len(card_ids), len(set(card_ids)))

    def test_voter_has_no_cards(self):
        self.assertEqual(self.cards(self.game.voters[0]), [])

    def test_pick(self):
        token = self.game.candidates[0]
        draw = self.cards(token)[1]

        response = self.api("post", f"game/card/{draw['id']}/pick/", token)

        self.assertEqual(response.status_code, 202)
        self.assertTrue(response.data["is_picked"])
        self.assertEqual(self.events(), [("card_picked", {"player_id": self.game.player_id(token)})])
        self.assertEqual(self.api("get", "game/card/me/picked/", token).data["id"], draw["id"])

    def test_pick_only_once(self):
        token = self.game.candidates[0]
        hand = self.cards(token)
        self.api("post", f"game/card/{hand[0]['id']}/pick/", token)
        self.assertEqual(self.api("post", f"game/card/{hand[1]['id']}/pick/", token).status_code, 400)

    def test_pick_someone_elses_card(self):
        other_draw = self.cards(self.game.candidates[0])[0]
        response = self.api("post", f"game/card/{other_draw['id']}/pick/", self.game.candidates[1])
        self.assertEqual(response.status_code, 404)

    def test_pick_after_first_round(self):
        self.pick_all(self.game)
        self.next_round(self.game)
        token = self.game.candidates[0]
        response = self.api("post", f"game/card/{self.cards(token)[2]['id']}/pick/", token)
        self.assertEqual(response.status_code, 400)


class RoundTests(GameTestCase):
    def setUp(self):
        super().setUp()
        self.game = self.start_game(7)

    def test_no_round_before_cards_picked(self):
        self.assertEqual(self.next_round(self.game).status_code, 400)

    def test_only_host_starts_round(self):
        self.pick_all(self.game)
        self.assertEqual(self.api("post", "game/round/start/", self.game.non_host).status_code, 403)

    def test_full_round_order(self):
        self.pick_all(self.game)
        self.events()

        speakers = []
        for number in range(1, len(self.game.candidates) + 1):
            response = self.next_round(self.game)
            self.assertEqual(response.status_code, 201)
            self.assertEqual(response.data["kind"], "speech")
            speakers.append(response.data["candidate"]["id"])

            current = self.api("get", "game/round/current/", self.game.voters[0]).data
            self.assertEqual(current["number"], number)
            self.assertFalse(current["is_over"])
            self.assertGreater(current["seconds_left"], 0)

            self.assertEqual(self.next_round(self.game).status_code, 400, "next round before the timer ran out")
            self.expire_rounds(self.game)

        self.assertCountEqual(speakers, [self.game.player_id(token) for token in self.game.candidates])

        voting = self.next_round(self.game)
        self.assertEqual(voting.data["kind"], "voting")
        self.assertIsNone(voting.data["candidate"])

        events = self.events()
        self.assertEqual([event for event, _ in events], ["round_started"] * (len(self.game.candidates) + 1))
        self.assertEqual(events[-1][1]["kind"], "voting")

    def test_finish_after_voting(self):
        self.play_until_voting(self.game)
        self.finish(self.game)

        self.assertEqual(self.api("get", "room/me/", self.game.host).data["status"], "finished")
        self.assertEqual(self.next_round(self.game).status_code, 400)


class InGameRestrictionTests(GameTestCase):
    def setUp(self):
        super().setUp()
        self.game = self.start_game()
        self.voter = self.game.non_host_voters[0]

    def test_cannot_join(self):
        response = self.api("post", f"room/{self.game.code}/join/", data={"nickname": "late", "avatar": "a"})
        self.assertEqual(response.status_code, 400)

    def test_cannot_change_ready(self):
        self.assertEqual(self.api("patch", "player/ready/", self.voter, {"is_ready": False}).status_code, 400)

    def test_cannot_leave(self):
        self.assertEqual(self.api("delete", "player/leave/", self.voter).status_code, 400)

    def test_cannot_kick(self):
        response = self.api("delete", f"room/players/{self.game.player_id(self.voter)}/", self.game.host)
        self.assertEqual(response.status_code, 400)

    def test_can_leave_after_finish(self):
        self.play_until_voting(self.game)
        self.finish(self.game)
        self.assertEqual(self.api("delete", "player/leave/", self.voter).status_code, 204)
