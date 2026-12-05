import os
import sys
import time

base = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(base, "2D_Engine"))
sys.path.insert(0, os.path.join(base, "algorithms"))
sys.path.insert(0, base)

from connect4_engine import ConnectFour, YELLOW, RED
from alphabeta import AlphaBetaAgent
from mcts import MCTSAgent


def ask_number(prompt, options):
    while True:
        text = input(prompt).strip()
        if text.isdigit() and int(text) in options:
            return int(text)
        print(f"Please type one of: {', '.join(str(o) for o in options)}")


def pick_agent(label):
    print(f"\n{label}:")
    print("1) Alpha-Beta")
    print("2) MCTS")
    choice = ask_number("Choose: ", (1, 2))
    if choice == 2:
        sims = ask_number("Simulations (100 / 1000 / 2000): ", (100, 1000, 2000))
        return MCTSAgent(sims)
    depth = ask_number("Depth (2 / 6 / 10): ", (2, 6, 10))
    return AlphaBetaAgent(depth)


def human_move(game):
    while True:
        text = input("Your move (0-6): ").strip()
        if text.isdigit() and game.is_legal(int(text)):
            return int(text)
        print("Illegal move, try again.")


def play(players):
    game = ConnectFour()
    game.display()
    while not game.is_terminal():
        player = players[game.turn]
        name = "Yellow" if game.turn == YELLOW else "Red"
        if player is None:
            move = human_move(game)
        else:
            start = time.perf_counter()
            move = player.choose_move(game)
            print(f"{name} ({player.name}) plays {move} in {time.perf_counter() - start:.2f}s")
        game.play(move)
        print()
        game.display()

    winner = game.winner()
    if winner == YELLOW:
        print("\nYellow wins!")
    elif winner == RED:
        print("\nRed wins!")
    else:
        print("\nDraw!")


def main():
    print("Connect Four")
    print("1) Human vs AI")
    print("2) AI vs AI")
    mode = ask_number("Choose: ", (1, 2))

    if mode == 2:
        yellow = pick_agent("Yellow AI")
        red = pick_agent("Red AI")
        play([yellow, red])
    else:
        ai = pick_agent("AI opponent")
        first = input("\nDo you want to play first? (y/n): ").strip().lower()
        if first == "y":
            play([None, ai])
        else:
            play([ai, None])
if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGame stopped.")
