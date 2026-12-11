from game.models import GameRound, Vote

from .helpers import GameTransactionTestCase


class DoubleClickTests(GameTransactionTestCase):
    """The same request sent twice at the same moment: exactly one must win, the other gets 400, never 500."""

    def setUp(self):
        super().setUp()
        self.game = self.start_game()

    def test_double_pick(self):
        token = self.game.candidates[0]
        draw_id = self.cards(token)[0]["id"]

        codes = self.in_parallel(lambda: self.api("post", f"game/card/{draw_id}/pick/", token))

        self.assertEqual(codes, [202, 400])

    def test_double_next_round(self):
        self.pick_all(self.game)

        codes = self.in_parallel(lambda: self.next_round(self.game))

        self.assertEqual(codes, [201, 400])
        self.assertEqual(GameRound.objects.filter(room_id=self.game.room_id).count(), 1)

    def test_double_vote(self):
        self.play_until_voting(self.game)
        voter = self.game.voters[0]
        candidate_id = self.game.player_id(self.game.candidates[0])

        codes = self.in_parallel(lambda: self.vote(voter, candidate_id))

        self.assertEqual(codes, [200, 400])
        self.assertEqual(Vote.objects.filter(voter_id=self.game.player_id(voter)).count(), 1)
