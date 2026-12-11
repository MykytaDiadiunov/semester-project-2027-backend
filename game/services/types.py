from typing import TypedDict

from game.models.card import Card
from player.models.player import Player


class CandidateResult(TypedDict):
    player: Player
    votes: int
    is_winner: bool
    picked_card: Card | None


class GameResults(TypedDict):
    candidates: list[CandidateResult]
    voted: int
    total: int


class VoteProgress(TypedDict):
    voted: int
    total: int
