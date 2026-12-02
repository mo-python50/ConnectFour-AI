# Copyright (CC) [YEAR] [AUTHOR NAME]
# CS1360 project, Imam Mohammad ibn Saud Islamic University (see connect4_engine.py).
"""Unit tests for the Connect Four game engine."""
import random
import unittest

from connect4_engine import ConnectFour, YELLOW, RED, EMPTY


def play_seq(moves):
    g = ConnectFour()
    for m in moves:
        g.play(m)
    return g


def perft(g, depth):
    """Number of positions after exactly `depth` plies (stops at finished games)."""
    if depth == 0 or g.is_terminal():
        return 1
    total = 0
    for m in g.legal_moves():
        g.play(m)
        total += perft(g, depth - 1)
        g.undo()
    return total


class TestInitialisation(unittest.TestCase):
    def test_initial_state(self):
        g = ConnectFour()
        self.assertEqual(len(g.board), 6)
        self.assertTrue(all(len(r) == 7 for r in g.board)) # checks number of rows
        self.assertTrue(all(v == EMPTY for row in g.grid() for v in row)) # checks if slots are empty
        self.assertEqual(g.turn, YELLOW)
        self.assertEqual(sorted(g.legal_moves()), list(range(7))) # compares initial available columns with a list from 0..6
        self.assertFalse(g.is_terminal())
        self.assertIsNone(g.result())


    # checks the reset method in engine
    def test_reset(self):
        g = play_seq([3, 3, 4])
        g.reset()
        self.assertEqual(g.history, [])
        self.assertEqual(g.turn, YELLOW)
        self.assertTrue(all(v == EMPTY for row in g.grid() for v in row))


class TestMoves(unittest.TestCase):
    # checks if the tokens fall on top of each other
    def test_gravity(self):
        g = play_seq([3, 3, 3])
        self.assertEqual(g.cell(0, 3), YELLOW)
        self.assertEqual(g.cell(1, 3), RED)
        self.assertEqual(g.cell(2, 3), YELLOW)
        self.assertEqual(g.cell(3, 3), EMPTY)

    # checks taking turns
    def test_turns_alternate(self):
        g = ConnectFour()
        g.play(0)
        self.assertEqual(g.turn, RED)
        g.play(0)
        self.assertEqual(g.turn, YELLOW)

    #checks if the column is full
    def test_full_column_illegal(self):
        g = play_seq([0, 0, 0, 0, 0, 0])
        self.assertFalse(g.is_legal(0))
        self.assertNotIn(0, g.legal_moves())
        self.assertEqual(len(g.legal_moves()), 6)
        with self.assertRaises(ValueError):
            g.play(0)

    # testing out of range numbers
    def test_out_of_range_columns(self):
        g = ConnectFour()
        for bad in (-1, 7, 100):
            with self.assertRaises(ValueError):
                g.play(bad)
        self.assertEqual(g.history, [])

    # testing non integer values which should be false
    def test_non_integer_columns_rejected(self):
        g = ConnectFour()
        for bad in (3.0, "3", None, True, 2.5, [3]):
            self.assertFalse(g.is_legal(bad), bad)
            with self.assertRaises(ValueError):
                g.play(bad)
        self.assertEqual(g.history, [])

    # testing the undo functions
    def test_undo_restores_state(self):
        g = play_seq([3, 4, 3, 4])
        before = (g.key(), g.turn, list(g.height), list(g.history))
        g.play(3)
        g.undo()
        self.assertEqual(before, (g.key(), g.turn, g.height, g.history))

    # testing undo on an empty board
    def test_undo_on_empty_game_raises_clear_error(self):
        g = ConnectFour()
        with self.assertRaises(ValueError):
            g.undo()
        g.play(3)
        g.undo()
        with self.assertRaises(ValueError):   # also after undoing everything
            g.undo()
        self.assertEqual(g.turn, YELLOW)
        self.assertEqual(g.height, [0] * 7)


    # tests if the copy function works
    def test_copy_is_independent(self):
        g = play_seq([3, 4])
        h = g.copy()
        h.play(0)
        self.assertEqual(len(g.history), 2)
        self.assertEqual(len(h.history), 3)
        self.assertEqual(g.cell(0, 0), EMPTY)


class TestWinDetection(unittest.TestCase):
    # tests horizontal wins (left to right or righ to left)
    def test_horizontal_win(self):
        g = play_seq([0, 0, 1, 1, 2, 2, 3])
        self.assertEqual(g.winner(), YELLOW)
        self.assertEqual(g.result(), 1)
        self.assertTrue(g.is_terminal())
        self.assertEqual(g.legal_moves(), [])

    def test_horizontal_win_by_middle_token(self):
        # the winning token completes the line in the MIDDLE of it
        g = play_seq([0, 0, 1, 1, 3, 3, 2])
        self.assertEqual(g.winner(), YELLOW)

    # tests vertical wins (top to bottom or bottom to top)
    def test_vertical_win(self):
        g = play_seq([0, 1, 0, 1, 0, 1, 0])
        self.assertEqual(g.winner(), YELLOW)

    def test_red_win(self):
        g = play_seq([0, 1, 2, 1, 2, 1, 3, 1])
        self.assertEqual(g.winner(), RED)
        self.assertEqual(g.result(), -1)

    def test_diagonal_up_right(self):
        g = play_seq([0, 1, 1, 2, 2, 3, 2, 3, 3, 6, 3])
        self.assertEqual(g.winner(), YELLOW)

    def test_diagonal_up_left(self):
        g = play_seq([3, 2, 2, 1, 1, 0, 1, 0, 0, 6, 0])
        self.assertEqual(g.winner(), YELLOW)

    def test_three_in_a_row_is_not_a_win(self):
        g = play_seq([0, 0, 1, 1, 2])
        self.assertIsNone(g.winner())
        self.assertFalse(g.is_terminal())
        
    
    def test_no_wrap_around_board_edge(self):
        # Yellow on bottom row cols 5,6 and cols 0,1: must NOT count as a line
        g = play_seq([5, 3, 6, 3, 0, 3, 1])
        self.assertIsNone(g.winner())

    def test_no_moves_after_game_over(self):
        g = play_seq([0, 0, 1, 1, 2, 2, 3])
        before = (g.key(), g.turn, list(g.history))
        with self.assertRaises(ValueError):
            g.play(4)
        self.assertFalse(g.is_legal(4))
        self.assertEqual(before, (g.key(), g.turn, g.history))
        g.undo()                       # undoing the winning move reopens the game
        self.assertFalse(g.is_terminal())
        g.play(3)
        self.assertEqual(g.winner(), YELLOW)

    def test_draw_exists(self):
        random.seed(1)
        found = False
        for _ in range(20000):
            g = ConnectFour()
            while not g.is_terminal():
                g.play(random.choice(g.legal_moves()))
            if g.is_draw():
                found = True
                self.assertEqual(g.result(), 0)
                self.assertEqual(len(g.history), 42)
                self.assertIsNone(g.winner())
                self.assertEqual(g.legal_moves(), [])
                break
        self.assertTrue(found, "no draw found in random playouts")


class TestSearchSupport(unittest.TestCase):
    # tests perft function by checking the number of possible game positioins matches the expected values at different depths  
    def test_perft_known_values(self):
        g = ConnectFour()
        for depth, expected in ((1, 7), (2, 49), (3, 343), (4, 2401),
                                (5, 16807), (6, 117649), (7, 823536)):  # 7^7 - 7 vertical wins
            self.assertEqual(perft(g, depth), expected, f"depth {depth}")

    # plays 300 games and verifies that undo restores the board into its initial state
    def test_random_games_consistency(self):
        random.seed(7)
        for _ in range(300):
            g = ConnectFour()
            while not g.is_terminal():
                g.play(random.choice(g.legal_moves()))
            self.assertIn(g.result(), (1, -1, 0))
            while g.history:
                g.undo()
            self.assertTrue(all(v == EMPTY for row in g.grid() for v in row))
            self.assertEqual(g.height, [0] * 7)


class TestDisplay(unittest.TestCase):
    def test_display_shape(self):
        g = play_seq([3, 3])
        text = g.display()
        lines = text.split("\n") # it divided the board into a list of 8 values using "\n" each string represents one line of the board
        self.assertEqual(len(lines), 8)           # 6 rows + separator + column numbers
        self.assertEqual(lines[4], ". . . R . . .")
        self.assertEqual(lines[5], ". . . Y . . .")
        self.assertEqual(lines[7], "0 1 2 3 4 5 6")


if __name__ == "__main__":
    unittest.main(verbosity=2)
