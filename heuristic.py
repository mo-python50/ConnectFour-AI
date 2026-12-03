from connect4_engine import COLS, DIRECTIONS, RED, ROWS, YELLOW


CENTER_COLUMN = COLS // 2
CENTER_WEIGHT = 3
WINDOW_WEIGHTS = (0, 1, 5, 20, 0)
WINDOWS = tuple(
    tuple((row + step * dr, col + step * dc) for step in range(4))
    for dr, dc in DIRECTIONS
    for row in range(ROWS)
    for col in range(COLS)
    if 0 <= row + 3 * dr < ROWS and 0 <= col + 3 * dc < COLS
)


def evaluate(board):
    grid = board.board
    center = [row[CENTER_COLUMN] for row in grid]
    score = CENTER_WEIGHT * (center.count(YELLOW) - center.count(RED))

    for (r1, c1), (r2, c2), (r3, c3), (r4, c4) in WINDOWS:
        cells = (grid[r1][c1], grid[r2][c2], grid[r3][c3], grid[r4][c4])
        yellow = cells.count(YELLOW)
        red = cells.count(RED)
        if red == 0:
            score += WINDOW_WEIGHTS[yellow]
        elif yellow == 0:
            score -= WINDOW_WEIGHTS[red]

    return score
