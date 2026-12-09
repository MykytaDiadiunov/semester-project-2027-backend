from http import HTTPMethod

from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from player.authentication import PlayerTokenAuthentication
from room.permisons.room import IsPlayer, IsRoomHost
from room.serializers.room import (
    CreatePlayerInputModelSerializer,
    CreateRoomModelSerializer,
    ReadRoomModelSerializer,
    RoomResponseSerializer,
)
from room.services.room import RoomService


class RoomViewSet(GenericViewSet):
    authentication_classes = [PlayerTokenAuthentication]
    lookup_field = "code"
    lookup_value_regex = r"[A-Za-z0-9]+"

    action_permissions = {
        "create": [AllowAny],
        "join": [AllowAny],
        "me": [IsPlayer],
        "kick": [IsRoomHost],
    }

    def get_permissions(self):
        classes = self.action_permissions.get(self.action, self.permission_classes)
        return [permission() for permission in classes]

    @extend_schema(request=CreateRoomModelSerializer, responses={201: RoomResponseSerializer})
    def create(self, request):
        room_serializer = CreateRoomModelSerializer(data=request.data)
        room_serializer.is_valid(raise_exception=True)

        (new_room, host) = RoomService.create_room(
            room_serializer.validated_data["room"],
            room_serializer.validated_data["player"],
        )

        return Response(
            RoomResponseSerializer({"room": new_room, "player": host}).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=[HTTPMethod.GET.value], url_path="me")
    def me(self, request):
        room = RoomService.get_room_by_code(request.user.room.code)
        return Response(ReadRoomModelSerializer(room).data)

    @action(detail=True, methods=[HTTPMethod.POST.value])
    def join(self, request, code: str):
        data = CreatePlayerInputModelSerializer(data=request.data)
        data.is_valid(raise_exception=True)

        room, player = RoomService.join_room(code, data.validated_data)
        return Response(
            RoomResponseSerializer({"room": room, "player": player}).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=[HTTPMethod.DELETE.value], url_path=r"players/(?P<player_id>[0-9a-f-]{36})")
    def kick(self, request, player_id: str):
        RoomService.kick_player(player_id, request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)
