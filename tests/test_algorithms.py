import unittest
from time import perf_counter

from alphabeta import AlphaBetaAgent
from connect4_engine import ConnectFour
from heuristic import evaluate
from mcts import SearchTimeout
from minimax import MinimaxAgent


def play_seq(moves):
    board = ConnectFour()
    for move in moves:
        board.play(move)
    return board


def board_state(board):
    return board.key(), board.turn, tuple(board.height), tuple(board.history)


class TestHeuristic(unittest.TestCase):
    def test_empty_board(self):
        self.assertEqual(evaluate(ConnectFour()), 0)

    def test_center_piece(self):
        self.assertEqual(evaluate(play_seq((3,))), 10)
        self.assertEqual(evaluate(play_seq((0,))), 3)

    def test_red_advantage(self):
        self.assertLess(evaluate(play_seq((0, 3))), 0)


class TestSearch(unittest.TestCase):
    def test_immediate_win_for_either_player(self):
        positions = (((0, 0, 1, 1, 2, 2), 3), ((0, 1, 2, 1, 2, 1, 3), 1))
        for agent_type in (MinimaxAgent, AlphaBetaAgent):
            for moves, winning_move in positions:
                with self.subTest(agent=agent_type.__name__, moves=moves):
                    self.assertEqual(agent_type(2).choose_move(play_seq(moves)), winning_move)

    def test_blocks_opponent(self):
        board = play_seq((0, 6, 1, 6, 2))
        for agent_type in (MinimaxAgent, AlphaBetaAgent):
            with self.subTest(agent=agent_type.__name__):
                self.assertEqual(agent_type(2).choose_move(board), 3)

    def test_alpha_beta_matches_minimax_and_prunes(self):
        positions = ((), (0, 6, 1, 6, 2))
        for moves in positions:
            with self.subTest(moves=moves):
                board = play_seq(moves)
                minimax = MinimaxAgent(4)
                alpha_beta = AlphaBetaAgent(4)
                self.assertEqual(alpha_beta.choose_move(board), minimax.choose_move(board))
                self.assertEqual(alpha_beta.last_value, minimax.last_value)
                self.assertLess(alpha_beta.last_nodes, minimax.last_nodes)

    def test_required_depths_preserve_board(self):
        board = play_seq((0, 6, 1, 6, 2))
        before = board_state(board)
        for depth in (2, 6, 10):
            with self.subTest(depth=depth):
                agent = AlphaBetaAgent(depth)
                self.assertEqual(agent.choose_move(board), 3)
                self.assertGreater(agent.last_nodes, 0)
                self.assertEqual(board_state(board), before)

    def test_depth_one_scores_after_one_move(self):
        board = ConnectFour()
        for agent_type in (MinimaxAgent, AlphaBetaAgent):
            with self.subTest(agent=agent_type.__name__):
                agent = agent_type(1)
                self.assertEqual(agent.choose_move(board), 3)
                self.assertEqual(agent.last_value, 10)
                self.assertEqual(agent.last_nodes, 8)

    def test_rejects_invalid_depths(self):
        for depth in (0, -1, 2.5, True):
            with self.subTest(depth=depth):
                with self.assertRaises(ValueError):
                    AlphaBetaAgent(depth)

    def test_rejects_finished_game(self):
        board = play_seq((0, 0, 1, 1, 2, 2, 3))
        with self.assertRaises(ValueError):
            AlphaBetaAgent(2).choose_move(board)

    def test_expired_deadline_preserves_board(self):
        board = play_seq((3, 4))
        before = board_state(board)
        agent = AlphaBetaAgent(10)
        agent.deadline = perf_counter() - 1
        with self.assertRaises(SearchTimeout):
            agent.choose_move(board)
        self.assertEqual(board_state(board), before)


if __name__ == '__main__':
    unittest.main(verbosity=2)
