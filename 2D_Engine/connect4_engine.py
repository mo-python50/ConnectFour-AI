
"""
Connect Four Game Engine (6 x 7) - CS1360 Artificial Intelligence Term Project

State space representation
--------------------------
    board[row][col]   a 6 x 7 matrix (list of lists), row 0 = BOTTOM row not top
    height[col]       number of tokens already in each column (= next free row)
    turn              player to move: YELLOW (MAX) or RED (MIN)
    history           list of the columns played so far (used by undo)

Players:  YELLOW = 0 (MAX, moves first),  RED = 1 (MIN),  EMPTY = -1
Columns are numbered 0..6 (left to right).

Public API (used by the Alpha-Beta agent, the MCTS agent and the game modes):
    legal_moves()  play(col)  undo()  copy()  is_terminal()  winner()
    is_draw()  result()  grid()  key()  display()  reset()
"""
from numbers import Integral

ROWS = 6
COLS = 7
YELLOW = 0  # MAX
RED = 1     # MIN
EMPTY = -1

# Centre-first move ordering: lets Alpha-Beta prune much more.
MOVE_ORDER = (3, 2, 4, 1, 5, 0, 6)

SYMBOLS = {YELLOW: "Y", RED: "R", EMPTY: "."}
DIRECTIONS = ((0, 1), (1, 0), (1, 1), (1, -1))  # horizontal, vertical, 2 diagonals


class ConnectFour:
    # ------------------------------------------------------------------
    # Board initialization
    # ------------------------------------------------------------------
    def __init__(self):
        self.reset()

    def reset(self):
        self.board = [[EMPTY] * COLS for _ in range(ROWS)]
        self.height = [0] * COLS
        self.turn = YELLOW
        self.history = []

    # ------------------------------------------------------------------
    # Legal move generation
    # ------------------------------------------------------------------
    def _column_open(self, col):
        """col is a real integer in 0..6 and the column is not full."""
        if isinstance(col, bool) or not isinstance(col, Integral):
            return False  # rejects 3.0, "3", None, True ...
        return 0 <= col < COLS and self.height[col] < ROWS

    def is_legal(self, col):
        """Legal = game still running AND the column is valid and not full."""
        return not self.is_terminal() and self._column_open(col)

    def legal_moves(self):
        """Non-full columns, centre-first. Empty list when the game is over."""
        if self.is_terminal():
            return []
        return [c for c in MOVE_ORDER if self.height[c] < ROWS]

    # ------------------------------------------------------------------
    # Making / undoing a move (undo avoids copying the board during search)
    # ------------------------------------------------------------------
    def play(self, col):
        if self.is_terminal():
            raise ValueError("Game is already over; no more moves allowed")
        if not self._column_open(col):
            raise ValueError(f"Illegal move: {col!r}")
        col = int(col)
        self.board[self.height[col]][col] = self.turn  # token falls to lowest free row
        self.height[col] += 1
        self.history.append(col)
        self.turn ^= 1

    def undo(self):
        if not self.history:
            raise ValueError("Nothing to undo: no moves have been played")
        col = self.history.pop()
        self.turn ^= 1
        self.height[col] -= 1
        self.board[self.height[col]][col] = EMPTY

    def copy(self):
        g = ConnectFour()
        g.board = [row[:] for row in self.board]
        g.height = self.height[:]
        g.turn = self.turn
        g.history = self.history[:]
        return g

    # ------------------------------------------------------------------
    # Terminal test
    # ------------------------------------------------------------------
    def last_move_wins(self):
        """Does the token just played complete 4 in a row?  Only lines through
        the last token are checked (a win can only be created by the last move)."""
        col = self.history[-1]
        row = self.height[col] - 1
        player = self.board[row][col]
        b = self.board
        for dr, dc in DIRECTIONS:
            count = 1
            for sign in (1, -1):               # walk both ways along the line
                r = row + sign * dr
                c = col + sign * dc
                while 0 <= r < ROWS and 0 <= c < COLS and b[r][c] == player:
                    count += 1
                    r += sign * dr
                    c += sign * dc
            if count >= 4:
                return True
        return False

    def winner(self):
        """YELLOW, RED, or None."""
        if self.history and self.last_move_wins(): # if history has values in its list
            return 1- self.turn               # Determines the player who last played
        return None



    def is_draw(self):
        return len(self.history) == ROWS * COLS and self.winner() is None

    def is_terminal(self):
        return len(self.history) == ROWS * COLS or (
            bool(self.history) and self.last_move_wins())

    def result(self):
        """+1 Yellow (MAX) won, -1 Red (MIN) won, 0 draw, None if still running."""
        w = self.winner()
        if w == YELLOW:
            return 1
        if w == RED:
            return -1
        return 0 if len(self.history) == ROWS * COLS else None

    # ------------------------------------------------------------------
    # Helpers for teammates (heuristic / hashing / display)
    # ------------------------------------------------------------------
    def cell(self, row, col): 
        """row 0 = bottom. Returns YELLOW, RED or EMPTY in chosen row, col."""
        return self.board[row][col]

    def grid(self):
        """6 x 7 matrix, it flips the board."""
        return [row[:] for row in reversed(self.board)]

    def key(self):
        """Hashable key of the position (for transposition tables / MCTS)."""
        return tuple(tuple(r) for r in self.board) # transform lists in board to tuple then the board itself to tuple

    # ------------------------------------------------------------------
    # Board display
    # ------------------------------------------------------------------
    def display(self):
        lines = [" ".join(SYMBOLS[v] for v in row) for row in self.grid()]
        lines.append("-------------")
        lines.append("0 1 2 3 4 5 6")
        text = "\n".join(lines)
        print(text)
        return text


if __name__ == "__main__":
    # Normal demo to show the board and when someone wins.
    g = ConnectFour()
    for m in (3, 3, 4, 4, 5, 5, 2):
        g.play(m)
        g.display()
        print()
    print("Winner:", {YELLOW: "Yellow", RED: "Red", None: "None"}[g.winner()])
