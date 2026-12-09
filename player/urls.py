from rest_framework import routers

from player.views.player import PlayerViewSet

router = routers.SimpleRouter()
router.register("", PlayerViewSet, basename="player")

urlpatterns = []

urlpatterns += router.urls
