from http import HTTPMethod

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ReadOnlyModelViewSet

from user.serializers.user import CompactUserSerializer, UserSerializer


class UserViewSet(ReadOnlyModelViewSet):
    queryset = get_user_model().objects.order_by("id")
    serializer_class = CompactUserSerializer
    permission_classes = [IsAuthenticated]

    @action(methods=[HTTPMethod.DELETE.value], detail=False)
    def logout(self, request, *args, **kwargs):
        Token.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(methods=[HTTPMethod.GET.value], detail=False)
    def current(self, request, *args, **kwargs):
        return Response(UserSerializer(request.user).data)
