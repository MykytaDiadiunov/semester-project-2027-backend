from http import HTTPMethod

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from player.authentication import PlayerTokenAuthentication
from player.serializers.player import ChangePlayerReadyStatusModelSerializer, ReadPlayerModelSerializer
from player.services.player import PlayerService
from room.permisons.room import IsPlayer


class PlayerViewSet(GenericViewSet):
    authentication_classes = [PlayerTokenAuthentication]
    permission_classes = [IsPlayer]

    @action(detail=False, methods=[HTTPMethod.GET.value], url_path="me")
    def me(self, request):
        return Response(ReadPlayerModelSerializer(request.user).data, status=status.HTTP_200_OK)

    @action(detail=False, methods=[HTTPMethod.DELETE.value], url_path="leave")
    def leave(self, request):
        PlayerService.leave_room(request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=False, methods=[HTTPMethod.PATCH.value], url_path="ready")
    def set_ready(self, request):
        ready_status_serializer = ChangePlayerReadyStatusModelSerializer(data=request.data)
        ready_status_serializer.is_valid(raise_exception=True)

        updated_player = PlayerService.set_ready_status(
            request.user, ready_status_serializer.validated_data["is_ready"]
        )
        return Response(ReadPlayerModelSerializer(updated_player).data, status=status.HTTP_200_OK)
