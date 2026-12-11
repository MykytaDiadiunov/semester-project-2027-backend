from rest_framework import routers

from game.views.card import CardDrawViewSet
from game.views.game import GameViewSet
from game.views.vote import VoteViewSet

router = routers.SimpleRouter()
router.register("", GameViewSet, basename="game")
router.register("card", CardDrawViewSet, basename="card")
router.register("vote", VoteViewSet, basename="vote")
urlpatterns = []

urlpatterns += router.urls
