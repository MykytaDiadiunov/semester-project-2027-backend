from asgiref.sync import async_to_sync, sync_to_async
from channels.testing import WebsocketCommunicator
from django.test import TransactionTestCase, override_settings

from core.asgi import application
from player.models import Player
from room.consumers import CLOSE_KICKED, CLOSE_UNAUTHORIZED
from room.events import PLAYER_KICKED, ROOM_UPDATED, broadcast
from room.services.room import RoomService

from .helpers import IN_MEMORY_CHANNEL_LAYERS


@override_settings(CHANNEL_LAYERS=IN_MEMORY_CHANNEL_LAYERS)
class RoomSocketTests(TransactionTestCase):
    def setUp(self):
        self.room, self.host = RoomService.create_room({"name": "Socket room", "max_players": 10}, {"nickname": "host", "avatar": "a"})
        _, self.guest = RoomService.join_room(self.room.code, {"nickname": "guest", "avatar": "a"})

    @staticmethod
    def socket(player: Player | None) -> WebsocketCommunicator:
        token = player.session_token if player else "not-a-token"
        return WebsocketCommunicator(application, f"/ws/room/?token={token}")

    def test_bad_token_is_rejected(self):
        async def run():
            connected, code = await self.socket(None).connect()
            self.assertFalse(connected)
            self.assertEqual(code, CLOSE_UNAUTHORIZED)

        async_to_sync(run)()

    def test_room_event_reaches_every_player(self):
        async def run():
            host, guest = self.socket(self.host), self.socket(self.guest)
            self.assertTrue((await host.connect())[0])
            self.assertTrue((await guest.connect())[0])

            await sync_to_async(broadcast)(self.room.id, ROOM_UPDATED, {"players": 2})

            expected = {"type": ROOM_UPDATED, "data": {"players": 2}}
            self.assertEqual(await host.receive_json_from(), expected)
            self.assertEqual(await guest.receive_json_from(), expected)
            await host.disconnect()
            await guest.disconnect()

        async_to_sync(run)()

    def test_other_rooms_do_not_get_the_event(self):
        async def run():
            _, stranger = await sync_to_async(RoomService.create_room)(
                {"name": "Other", "max_players": 10}, {"nickname": "stranger", "avatar": "a"}
            )
            socket = self.socket(stranger)
            await socket.connect()

            await sync_to_async(broadcast)(self.room.id, ROOM_UPDATED, {})

            self.assertTrue(await socket.receive_nothing())
            await socket.disconnect()

        async_to_sync(run)()

    def test_kicked_player_socket_is_closed(self):
        async def run():
            host, guest = self.socket(self.host), self.socket(self.guest)
            await host.connect()
            await guest.connect()

            await sync_to_async(broadcast)(self.room.id, PLAYER_KICKED, {"player_id": str(self.guest.id)})

            self.assertEqual((await guest.receive_json_from())["type"], PLAYER_KICKED)
            self.assertEqual(await guest.receive_output(), {"type": "websocket.close", "code": CLOSE_KICKED})
            self.assertEqual((await host.receive_json_from())["type"], PLAYER_KICKED)
            self.assertTrue(await host.receive_nothing(), "host stays connected")
            await host.disconnect()

        async_to_sync(run)()
