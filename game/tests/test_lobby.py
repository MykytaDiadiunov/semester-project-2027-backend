import uuid

from room.models import Room

from .helpers import GameTestCase


class AuthTests(GameTestCase):
    def test_no_token(self):
        self.assertIn(self.api("get", "room/me/").status_code, (401, 403))

    def test_bad_token(self):
        self.assertEqual(self.api("get", "room/me/", "not-a-token").status_code, 401)

    def test_only_host_can_start_and_kick(self):
        _, _, tokens = self.lobby(5)
        self.assertEqual(self.api("post", "game/start/", tokens[1]).status_code, 403)
        self.assertEqual(self.api("delete", f"room/players/{uuid.uuid4()}/", tokens[1]).status_code, 403)


class CreateAndJoinTests(GameTestCase):
    def test_create_room_makes_host(self):
        room, token = self.create_room()
        me = self.api("get", "player/me/", token).data
        self.assertTrue(me["is_host"])
        self.assertEqual(room["status"], "lobby")

    def test_create_without_player(self):
        self.assertEqual(self.api("post", "room/", data={"room": {"name": "x"}}).status_code, 400)

    def test_join_broadcasts_room(self):
        room, _ = self.create_room()
        self.events()
        self.join(room["code"], "guest")
        [(event, data)] = self.events()
        self.assertEqual(event, "room_updated")
        self.assertEqual(len(data["players"]), 2)

    def test_join_code_is_case_insensitive(self):
        room, _ = self.create_room()
        response = self.api("post", f"room/{room['code'].lower()}/join/", data={"nickname": "x", "avatar": "a"})
        self.assertEqual(response.status_code, 201)

    def test_join_unknown_code(self):
        response = self.api("post", "room/ZZZZZ/join/", data={"nickname": "x", "avatar": "a"})
        self.assertEqual(response.status_code, 404)

    def test_join_full_room(self):
        _, code, _ = self.lobby(2, max_players=2)
        response = self.api("post", f"room/{code}/join/", data={"nickname": "x", "avatar": "a"})
        self.assertEqual(response.status_code, 400)


class ReadyTests(GameTestCase):
    def test_ready_broadcasts_room(self):
        _, _, tokens = self.lobby(2)
        self.events()
        response = self.api("patch", "player/ready/", tokens[1], {"is_ready": True})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["is_ready"])
        [(event, data)] = self.events()
        self.assertEqual(event, "room_updated")
        self.assertTrue(next(p for p in data["players"] if p["nickname"] == "player0")["is_ready"])

    def test_ready_requires_value(self):
        _, _, tokens = self.lobby(1)
        self.assertEqual(self.api("patch", "player/ready/", tokens[0], {}).status_code, 400)


class KickTests(GameTestCase):
    def test_kick(self):
        _, _, tokens = self.lobby(3)
        victim_id = self.api("get", "player/me/", tokens[2]).data["id"]
        self.events()

        response = self.api("delete", f"room/players/{victim_id}/", tokens[0])

        self.assertEqual(response.status_code, 204)
        self.assertEqual(self.api("get", "player/me/", tokens[2]).status_code, 401)
        events = self.events()
        self.assertEqual([event for event, _ in events], ["room_updated", "player_kicked"])
        self.assertEqual(len(events[0][1]["players"]), 2)
        self.assertEqual(events[1][1], {"player_id": victim_id})

    def test_kick_self(self):
        _, _, tokens = self.lobby(2)
        host_id = self.api("get", "player/me/", tokens[0]).data["id"]
        self.assertEqual(self.api("delete", f"room/players/{host_id}/", tokens[0]).status_code, 400)

    def test_kick_player_from_other_room(self):
        _, _, tokens = self.lobby(2)
        _, other_token = self.create_room("other")
        other_id = self.api("get", "player/me/", other_token).data["id"]
        self.assertEqual(self.api("delete", f"room/players/{other_id}/", tokens[0]).status_code, 404)


class LeaveTests(GameTestCase):
    def test_host_leaves_next_player_becomes_host(self):
        _, _, tokens = self.lobby(2)
        self.events()

        self.assertEqual(self.api("delete", "player/leave/", tokens[0]).status_code, 204)

        self.assertTrue(self.api("get", "player/me/", tokens[1]).data["is_host"])
        [(event, data)] = self.events()
        self.assertEqual(event, "room_updated")
        self.assertEqual(data["host"]["nickname"], "player0")

    def test_last_player_leaves_room_is_deleted(self):
        room_id, _, tokens = self.lobby(1)
        self.events()

        self.assertEqual(self.api("delete", "player/leave/", tokens[0]).status_code, 204)

        self.assertFalse(Room.objects.filter(id=room_id).exists())
        self.assertEqual(self.events(), [])
        self.assertEqual(self.api("get", "player/me/", tokens[0]).status_code, 401)
