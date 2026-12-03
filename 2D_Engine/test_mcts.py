import time
import unittest
from connect4_engine import ConnectFour
from mcts_part import MCTSAgent


class TestMCTS(unittest.TestCase):
    def test_settings(self):
        for s in (100, 1000, 2000):
            board = ConnectFour()
            before = (board.key(), board.turn, board.history[:])
            agent = MCTSAgent(s, seed=1)
            start = time.perf_counter()
            move = agent.choose_move(board)
            print(f's={s}, column={move}, time={time.perf_counter()-start:.4f}s')
            self.assertIn(move, board.legal_moves())
            self.assertEqual(agent.last_nodes, s)
            self.assertEqual(before, (board.key(), board.turn, board.history))

    def test_win(self):
        for s in (100, 1000, 2000):
            board = ConnectFour()
            for move in (0, 0, 1, 1, 2, 2):
                board.play(move)
            self.assertEqual(MCTSAgent(s, seed=1).choose_move(board), 3)

    def test_block(self):
        board = ConnectFour()
        for move in (0, 6, 1, 6, 2):
            board.play(move)
        self.assertEqual(MCTSAgent(2000, seed=1).choose_move(board), 3)

    def test_full_game(self):
        board = ConnectFour()
        agents = [MCTSAgent(100, seed=1), MCTSAgent(100, seed=2)]
        while not board.is_terminal():
            move = agents[board.turn].choose_move(board)
            self.assertIn(move, board.legal_moves())
            board.play(move)
        self.assertLessEqual(len(board.history), 42)


if __name__ == '__main__':
    unittest.main(verbosity=2)
