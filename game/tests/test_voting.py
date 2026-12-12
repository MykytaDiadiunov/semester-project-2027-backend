import uuid

from .helpers import GameTestCase


class VoteTests(GameTestCase):
    def setUp(self):
        super().setUp()
        self.game = self.start_game(7)
        self.candidate_id = self.game.player_id(self.game.candidates[0])

    def test_no_vote_before_voting_round(self):
        self.pick_all(self.game)
        self.next_round(self.game)
        self.assertEqual(self.vote(self.game.voters[0], self.candidate_id).status_code, 404)

    def test_vote_and_progress_event(self):
        self.play_until_voting(self.game)
        self.events()

        for voter in self.game.voters[:3]:
            self.assertEqual(self.vote(voter, self.candidate_id).status_code, 200)

        total = len(self.game.voters)
        self.assertEqual(
            self.events(),
            [("vote_cast", {"voted": count, "total": total}) for count in (1, 2, 3)],
        )

    def test_voting_can_not_be_closed_early_while_someone_has_not_voted(self):
        self.play_until_voting(self.game)
        for voter in self.game.voters[:-1]:
            self.vote(voter, self.candidate_id)

        self.assertEqual(self.next_round(self.game).status_code, 400)

    def test_voting_is_closed_early_once_everyone_voted(self):
        self.play_until_voting(self.game)
        for voter in self.game.voters:
            self.assertEqual(self.vote(voter, self.candidate_id).status_code, 200)

        # no expire_rounds(): the voting timer is still running
        self.assertEqual(self.next_round(self.game).status_code, 201)
        self.assertEqual(self.results(self.game.host).status_code, 200)

    def test_vote_once(self):
        self.play_until_voting(self.game)
        self.vote(self.game.voters[0], self.candidate_id)
        self.assertEqual(self.vote(self.game.voters[0], self.candidate_id).status_code, 400)

    def test_candidate_cannot_vote(self):
        self.play_until_voting(self.game)
        other_candidate = self.game.player_id(self.game.candidates[1])
        self.assertEqual(self.vote(self.game.candidates[0], other_candidate).status_code, 400)

    def test_vote_for_non_candidate(self):
        self.play_until_voting(self.game)
        not_candidate = self.game.player_id(self.game.voters[1])
        self.assertEqual(self.vote(self.game.voters[0], not_candidate).status_code, 404)

    def test_vote_for_unknown_player(self):
        self.play_until_voting(self.game)
        self.assertEqual(self.vote(self.game.voters[0], str(uuid.uuid4())).status_code, 400)

    def test_vote_for_candidate_of_another_room(self):
        other_game = self.start_game()
        self.play_until_voting(self.game)
        foreign_candidate = other_game.player_id(other_game.candidates[0])
        self.assertEqual(self.vote(self.game.voters[0], foreign_candidate).status_code, 404)

    def test_vote_after_voting_round_is_over(self):
        self.play_until_voting(self.game)
        self.expire_rounds(self.game)
        self.assertEqual(self.vote(self.game.voters[0], self.candidate_id).status_code, 400)


class ResultsTests(GameTestCase):
    def setUp(self):
        super().setUp()
        self.game = self.start_game(7)
        self.first, self.second = (self.game.player_id(token) for token in self.game.candidates)

    def test_not_before_game_is_finished(self):
        self.play_until_voting(self.game)
        self.assertEqual(self.results(self.game.voters[0]).status_code, 400)

    def test_winner_and_event(self):
        self.play_until_voting(self.game)
        for voter, candidate in zip(self.game.voters, [self.first, self.first, self.second]):
            self.vote(voter, candidate)
        self.events()

        self.finish(self.game)

        [(event, payload)] = self.events()
        self.assertEqual(event, "game_finished")

        results = self.results(self.game.voters[0])
        self.assertEqual(results.status_code, 200)
        self.assertEqual(payload, results.data, "socket event and GET return the same results")

        rows = [(row["player"]["id"], row["votes"], row["is_winner"]) for row in results.data["candidates"]]
        self.assertEqual(rows, [(self.first, 2, True), (self.second, 1, False)])
        self.assertEqual(results.data["voted"], 3)
        self.assertEqual(results.data["total"], len(self.game.voters))

    def test_results_show_picked_card(self):
        picked = {token: self.cards(token)[0]["card"]["id"] for token in self.game.candidates}
        self.play_until_voting(self.game)
        self.finish(self.game)

        rows = {row["player"]["id"]: row["picked_card"]["id"] for row in self.results(self.game.host).data["candidates"]}
        self.assertEqual(rows, {self.game.player_id(token): card for token, card in picked.items()})

    def test_tie_has_two_winners(self):
        self.play_until_voting(self.game)
        self.vote(self.game.voters[0], self.first)
        self.vote(self.game.voters[1], self.second)
        self.finish(self.game)

        rows = self.results(self.game.host).data["candidates"]
        self.assertEqual([row["is_winner"] for row in rows], [True, True])

    def test_no_votes_no_winner(self):
        self.play_until_voting(self.game)
        self.finish(self.game)

        results = self.results(self.game.host).data
        self.assertEqual(results["voted"], 0)
        self.assertFalse(any(row["is_winner"] for row in results["candidates"]))
