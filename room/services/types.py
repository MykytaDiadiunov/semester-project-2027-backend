from typing import NotRequired, TypedDict


class RoomCreateData(TypedDict):
    name: str
    max_players: NotRequired[int]


class PlayerCreateData(TypedDict):
    nickname: str
    avatar: str


class JoinRoomData(TypedDict):
    player: PlayerCreateData
    room_code: str
