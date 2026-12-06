from django.db import models


class RoomStatusChoice(models.TextChoices):
    LOBBY = "lobby", "Lobby"
    IN_GAME = "in_game", "In Game"
    FINISHED = "finished", "Finished"
