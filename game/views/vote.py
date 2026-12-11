from http import HTTPMethod

from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from game.serializers.vote import GameResultsSerializer, VoteReadModelSerializer, VoteSerializer
from game.services.vote import VoteService
from room.permisons.room import IsPlayer


class VoteViewSet(GenericViewSet):
    permission_classes = [IsPlayer]

    @extend_schema(
        summary="Vote for a candidate in the voting round",
        request=VoteSerializer,
        responses={200: VoteReadModelSerializer},
    )
    def create(self, request):
        vote_serializer = VoteSerializer(data=request.data)
        vote_serializer.is_valid(raise_exception=True)

        vote = VoteService.vote_for_player(request.user, vote_serializer.validated_data["candidate"].id)

        return Response(VoteReadModelSerializer(vote).data, status=status.HTTP_200_OK)

    @extend_schema(summary="Results of the finished game", responses={200: GameResultsSerializer})
    @action(detail=False, methods=[HTTPMethod.GET.value])
    def result(self, request):
        vote_result = VoteService.get_room_results(request.user)
        return Response(GameResultsSerializer(vote_result).data, status=status.HTTP_200_OK)
