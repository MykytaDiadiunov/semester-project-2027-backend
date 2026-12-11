from django.urls import path

from room.consumers import RoomConsumer

websocket_urlpatterns = [
    path("ws/room/", RoomConsumer.as_asgi()),
]
