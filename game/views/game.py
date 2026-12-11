from http import HTTPMethod

from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from game.serializers.round import ReadRoundModelSerializer
from game.services.game import GameService
from room.permisons.room import IsPlayer, IsRoomHost


class GameViewSet(GenericViewSet):
    permission_classes = [IsRoomHost]

    @extend_schema(summary="Current round of the player's room", responses={200: ReadRoundModelSerializer})
    @action(detail=False, methods=[HTTPMethod.GET.value], url_path="round/current", permission_classes=[IsPlayer])
    def current_round(self, request):
        current_round = GameService.get_current_round(request.user)
        return Response(ReadRoundModelSerializer(current_round).data, status=status.HTTP_200_OK)

    @extend_schema(
        summary="Start the game: assign roles and deal cards (host only)",
        request=None,
        responses={201: None},
    )
    @action(detail=False, methods=[HTTPMethod.POST.value], url_path="start")
    def start_game(self, request):
        GameService.start_game(request.user)
        return Response(status=status.HTTP_201_CREATED)

    @extend_schema(
        summary="Start the next round or finish the game (host only)",
        description=(
            "Creates the next speech round, then the voting round after all candidates spoke. "
            "After the voting round the game is finished and the response has no body."
        ),
        request=None,
        responses={
            201: OpenApiResponse(
                ReadRoundModelSerializer,
                description="New round, or empty body when the game was finished",
            )
        },
    )
    @action(detail=False, methods=[HTTPMethod.POST.value], url_path="round/start")
    def start_next_round(self, request):
        new_round = GameService.start_next_round(request.user)
        if new_round:
            return Response(ReadRoundModelSerializer(new_round).data, status=status.HTTP_201_CREATED)

        return Response(status=status.HTTP_201_CREATED)
