from channels.generic.websocket import AsyncJsonWebsocketConsumer

from room.events import PLAYER_KICKED, room_group_name

CLOSE_UNAUTHORIZED = 4001
CLOSE_KICKED = 4003


class RoomConsumer(AsyncJsonWebsocketConsumer):
    """
    Server -> client only. Clients don't send anything here: every action goes through REST,
    the socket just pushes room events so screens update without polling.

    Message format sent to the client: {"type": "<event name>", "data": {...}}
    """

    async def connect(self) -> None:
        player = self.scope.get("player")
        if player is None:
            await self.close(code=CLOSE_UNAUTHORIZED)
            return

        self.player_id = str(player.id)
        self.group_name = room_group_name(player.room_id)

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, code: int) -> None:
        # Disconnect is not leaving: the player stays in the room and can reconnect with the same token.
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive_json(self, content, **kwargs) -> None:
        pass

    async def room_event(self, message: dict) -> None:
        """Handler for group messages with "type": "room.event" (see room.events.broadcast)."""
        await self.send_json({"type": message["event"], "data": message["data"]})

        if message["event"] == PLAYER_KICKED and message["data"].get("player_id") == self.player_id:
            await self.close(code=CLOSE_KICKED)
