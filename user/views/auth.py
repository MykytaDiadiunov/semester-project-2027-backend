from typing import cast

from django.db import transaction
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.response import Response
from rest_framework.views import APIView

from user.serializers.auth import RegisterUserSerializer
from user.serializers.user import UserSerializer


class LoginView(ObtainAuthToken):
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = cast(dict, serializer.validated_data)["user"]
        Token.objects.get_or_create(user=user)
        return Response(UserSerializer(user).data, status=status.HTTP_200_OK)


class RegisterView(APIView):
    @transaction.atomic
    def post(self, request, *args, **kwargs):
        serializer = RegisterUserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        Token.objects.get_or_create(user=user)
        return Response({"user": UserSerializer(user).data}, status=status.HTTP_201_CREATED)
