from rest_framework import routers

from room.views.room import RoomViewSet

router = routers.SimpleRouter()
router.register("", RoomViewSet, basename="room")

urlpatterns = []

urlpatterns += router.urls
