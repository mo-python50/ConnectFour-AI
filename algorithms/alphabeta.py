from math import inf

from connect4_engine import YELLOW

if __package__:
    from .minimax import MinimaxAgent
else:
    from minimax import MinimaxAgent


class AlphaBetaAgent(MinimaxAgent):
    def __init__(self, depth):
        super().__init__(depth)
        self.name = f'AlphaBeta(k={self.depth})'

    def _search(self, board, depth, alpha=-inf, beta=inf):
        score = self._position_score(board, depth)
        if score is not None:
            return score, None

        maximizing = board.turn == YELLOW
        best_score = -inf if maximizing else inf
        best_move = None
        for move in board.legal_moves():
            board.play(move)
            score, _ = self._search(board, depth - 1, alpha, beta)
            board.undo()
            if maximizing:
                if score > best_score:
                    best_score, best_move = score, move
                alpha = max(alpha, best_score)
            else:
                if score < best_score:
                    best_score, best_move = score, move
                beta = min(beta, best_score)
            if alpha >= beta:
                break

        return best_score, best_move
