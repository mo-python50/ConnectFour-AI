import math
import random
import time


class SearchTimeout(Exception):
    pass


class MCTSNode:
    def __init__(self, board, parent=None, move=None):
        self.board = board
        self.parent = parent
        self.move = move
        self.player = parent.board.turn if parent else None
        self.children = []
        self.moves = [] if board.is_terminal() else board.legal_moves()
        self.visits = 0
        self.wins = 0

    def uct(self, c):
        if self.visits == 0:
            return math.inf
        return self.wins / self.visits + c * math.sqrt(
            math.log(self.parent.visits) / self.visits)


class MCTSAgent:
    def __init__(self, simulations, seed=None, c_param=1.41):
        if simulations < 1:
            raise ValueError('Simulations must be positive')
        self.sims = simulations
        self.c = c_param
        self.rng = random.Random(seed)
        self.name = f'MCTS(s={simulations})'
        self.deadline = None
        self.last_nodes = 0

    def select(self, node):
        while not node.moves and node.children:
            node = max(node.children, key=lambda child: child.uct(self.c))
        return node

    def expand(self, node):
        if not node.moves:
            return node
        move = self.rng.choice(node.moves)
        node.moves.remove(move)
        board = node.board.copy()
        board.play(move)
        child = MCTSNode(board, node, move)
        node.children.append(child)
        return child

    def simulate(self, node):
        board = node.board.copy()
        while not board.is_terminal():
            board.play(self.rng.choice(board.legal_moves()))
        return board.winner()

    def backpropagate(self, node, winner):
        while node is not None:
            node.visits += 1
            if winner is None:
                node.wins += 0.5
            elif winner == node.player:
                node.wins += 1
            node = node.parent

    def choose_move(self, board):
        self.last_nodes = 0
        if board.is_terminal():
            raise ValueError('Game is over')
        root = MCTSNode(board.copy())
        if len(root.moves) == 1:
            return root.moves[0]
        for i in range(self.sims):
            if self.deadline is not None and time.perf_counter() >= self.deadline:
                raise SearchTimeout()
            node = self.select(root)
            node = self.expand(node)
            winner = self.simulate(node)
            self.backpropagate(node, winner)
            self.last_nodes += 1
        return max(root.children, key=lambda child: child.visits).move
