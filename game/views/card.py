import uuid
from http import HTTPMethod

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from game.models.card import CardDraw
from game.serializers.card import ReadCardDrawModelSerializer
from game.services.card import CardDrawService
from room.permisons.room import IsPlayer


class CardDrawViewSet(GenericViewSet):
    permission_classes = [IsPlayer]
    queryset = CardDraw.objects.none()  # only for Swagger: lets it see the model behind {id}

    @extend_schema(summary="Card picked by the current player", responses={200: ReadCardDrawModelSerializer})
    @action(detail=False, methods=[HTTPMethod.GET.value], url_path="me/picked")
    def get_player_picked_card(self, request):
        draw = CardDrawService.get_player_picked_card(request.user)
        return Response(ReadCardDrawModelSerializer(draw).data, status=status.HTTP_200_OK)

    @extend_schema(
        summary="Cards dealt to the current player",
        responses={200: ReadCardDrawModelSerializer(many=True)},
    )
    @action(detail=False, methods=[HTTPMethod.GET.value], url_path="me")
    def get_user_cards(self, request):
        draws = CardDrawService.get_player_cards(request.user)
        return Response(
            ReadCardDrawModelSerializer(draws, many=True).data,
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        summary="Pick one of the dealt cards",
        parameters=[OpenApiParameter("id", OpenApiTypes.UUID, OpenApiParameter.PATH, description="Card draw id")],
        request=None,
        responses={202: ReadCardDrawModelSerializer},
    )
    @action(detail=True, methods=[HTTPMethod.POST.value], url_path="pick")
    def pick_card(self, request, pk: uuid.UUID):
        card_draw = CardDrawService.pick_card(request.user, pk)
        return Response(ReadCardDrawModelSerializer(card_draw).data, status=status.HTTP_202_ACCEPTED)
