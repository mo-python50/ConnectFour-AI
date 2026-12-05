import os
import sys
import time
project_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(project_dir, "2D_Engine"))
sys.path.insert(0, os.path.join(project_dir, "algorithms"))
sys.path.insert(0, project_dir)

from connect4_engine import ConnectFour, YELLOW, RED
from alphabeta import AlphaBetaAgent
from mcts import MCTSAgent


def ask_choice(prompt, options):
    while True:
        user_input = input(prompt).strip()
        if user_input.isdigit() and int(user_input) in options:
            return int(user_input)
        print(f"Please type one of: {', '.join(str(o) for o in options)}")


def choose_ai_player(label):
    print(f"\n{label}:")
    print("1) Alpha-Beta")
    print("2) MCTS")
    choice = ask_choice("Choose: ", (1, 2))
    if choice == 2:
        sims = ask_choice("Simulations (100 / 1000 / 2000): ", (100, 1000, 2000))
        return MCTSAgent(sims)
    depth = ask_choice("Depth (2 / 6 / 10): ", (2, 6, 10))
    return AlphaBetaAgent(depth)


def human_move(game):
    while True:
        user_input = input("Your move (0-6): ").strip()
        if user_input.isdigit() and game.is_legal(int(user_input)):
            return int(user_input)
        print("Illegal move, try again.")


def run_game(players):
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
    mode = ask_choice("Choose: ", (1, 2))
    if mode == 2:
        yellow = choose_ai_player("Yellow AI")
        red = choose_ai_player("Red AI")
        run_game([yellow, red])
    else:
        ai = choose_ai_player("AI opponent")
        human_first = input("\nDo you want to play first? (y/n): ").strip().lower()
        if human_first == "y":
            run_game([None, ai])
        else:
            run_game([ai, None])
if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGame stopped.")
