from math import inf
from numbers import Integral
from time import perf_counter

from connect4_engine import YELLOW
from heuristic import evaluate

if __package__:
    from .mcts import SearchTimeout
else:
    from mcts import SearchTimeout


WIN_SCORE = 10_000


class MinimaxAgent:
    def __init__(self, depth):
        if isinstance(depth, bool) or not isinstance(depth, Integral) or depth < 1:
            raise ValueError('Depth must be a positive integer')
        self.depth = int(depth)
        self.name = f'Minimax(k={self.depth})'
        self.deadline = None
        self.last_nodes = 0
        self.last_value = None

    def choose_move(self, board):
        self.last_nodes = 0
        self.last_value = None
        if board.is_terminal():
            raise ValueError('Game is over')
        self.last_value, move = self._search(board.copy(), self.depth)
        return move

    def _position_score(self, board, depth):
        if self.deadline is not None and perf_counter() >= self.deadline:
            raise SearchTimeout()
        self.last_nodes += 1
        result = board.result()
        if result is not None:
            return result * (WIN_SCORE - (self.depth - depth))
        if depth == 0:
            return evaluate(board)
        return None

    def _search(self, board, depth):
        score = self._position_score(board, depth)
        if score is not None:
            return score, None

        maximizing = board.turn == YELLOW
        best_score = -inf if maximizing else inf
        best_move = None
        for move in board.legal_moves():
            board.play(move)
            score, _ = self._search(board, depth - 1)
            board.undo()
            improved = score > best_score if maximizing else score < best_score
            if improved:
                best_score, best_move = score, move

        return best_score, best_move
