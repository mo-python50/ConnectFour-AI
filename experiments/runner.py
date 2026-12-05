import csv
import os
import sys
import time

base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(base, "2D_Engine"))
sys.path.insert(0, os.path.join(base, "algorithms"))
sys.path.insert(0, base)

from connect4_engine import ConnectFour, YELLOW, RED
from alphabeta import AlphaBetaAgent
from mcts import MCTSAgent, SearchTimeout

TIME_LIMIT = 30 * 60
DEPTHS = [2, 6, 10]
SIMULATIONS = [100, 1000, 2000]
MCTS_GAMES = 20
FINAL_GAMES = 20

rows = []


def play_game(experiment, yellow, red):
    game = ConnectFour()
    agents = [yellow, red]
    times = [0.0, 0.0]
    moves = [0, 0]
    start = time.perf_counter()
    for agent in agents:
        agent.deadline = start + TIME_LIMIT
    result = ""
    try:
        while not game.is_terminal():
            player = game.turn
            move_start = time.perf_counter()
            move = agents[player].choose_move(game)
            times[player] += time.perf_counter() - move_start
            moves[player] += 1
            game.play(move)
    except SearchTimeout:
        result = "Timeout"

    if not result:
        winner = game.winner()
        if winner == YELLOW:
            result = "Yellow"
        elif winner == RED:
            result = "Red"
        else:
            result = "Draw"

    row = {
        "experiment": experiment,
        "yellow": yellow.name,
        "red": red.name,
        "winner": result,
        "moves": len(game.history),
        "game_time": round(time.perf_counter() - start, 3),
        "yellow_time": round(times[0], 3),
        "red_time": round(times[1], 3),
        "yellow_avg_move": round(times[0] / max(moves[0], 1), 4),
        "red_avg_move": round(times[1] / max(moves[1], 1), 4),
    }
    rows.append(row)
    print(f"{experiment}: {row['yellow']} vs {row['red']} -> {result} "
          f"({row['moves']} moves, {row['game_time']}s)")
    return row
def points(name, games):
    total = 0
    for game_row in games:
        if game_row["winner"] == "Draw":
            if name in (game_row["yellow"], game_row["red"]):
                total += 0.5
        elif game_row["winner"] == "Yellow" and game_row["yellow"] == name:
            total += 1
        elif game_row["winner"] == "Red" and game_row["red"] == name:
            total += 1
    return total


def best_config(names, games):
    return max(reversed(names), key=lambda n: points(n, games))


def experiment_a():
    games = []
    for depth_yellow in DEPTHS:
        for depth_red in DEPTHS:
            games.append(play_game("A", AlphaBetaAgent(depth_yellow), AlphaBetaAgent(depth_red)))
    return games
def experiment_b():
    games = []
    seed = 0
    for sims_yellow in SIMULATIONS:
        for sims_red in SIMULATIONS:
            for i in range(MCTS_GAMES):
                seed += 1
                games.append(play_game("B", MCTSAgent(sims_yellow, seed=seed), MCTSAgent(sims_red, seed=seed + 1000)))
    return games


def experiment_c(depth, sims):
    for i in range(FINAL_GAMES):
        if i % 2 == 0:
            play_game("C", AlphaBetaAgent(depth), MCTSAgent(sims, seed=i))
        else:
            play_game("C", MCTSAgent(sims, seed=i), AlphaBetaAgent(depth))


def summary():
    print("\nSummary")
    print(f"{'experiment':<11}{'agent':<18}{'games':>6}{'wins':>6}{'draws':>6}{'losses':>7}{'avg move (s)':>14}")
    agent_keys = []
    for r in rows:
        for side in ("yellow", "red"):
            if (r["experiment"], r[side]) not in agent_keys:
                agent_keys.append((r["experiment"], r[side]))
    for exp, name in agent_keys:
        played = wins = draws = 0
        move_times = []
        for r in rows:
            if r["experiment"] != exp:
                continue
            for side, color in (("yellow", "Yellow"), ("red", "Red")):
                if r[side] == name:
                    played += 1
                    move_times.append(r[side + "_avg_move"])
                    if r["winner"] == color:
                        wins += 1
                    elif r["winner"] == "Draw":
                        draws += 1
        avg = sum(move_times) / len(move_times)
        print(f"{exp:<11}{name:<18}{played:>6}{wins:>6}{draws:>6}{played - wins - draws:>7}{avg:>14.4f}")


def main():
    games_a = experiment_a()
    games_b = experiment_b()
    best_ab = best_config([f"AlphaBeta(k={d})" for d in DEPTHS], games_a)
    best_mcts = best_config([f"MCTS(s={s})" for s in SIMULATIONS], games_b)
    print(f"\nBest Alpha-Beta: {best_ab}")
    print(f"Best MCTS: {best_mcts}\n")
    depth = int(best_ab.split("=")[1].rstrip(")"))
    sims = int(best_mcts.split("=")[1].rstrip(")"))
    experiment_c(depth, sims)
    summary()
    out_dir = os.path.join(base, "results")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "results.csv")
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nSaved {path}")
if __name__ == "__main__":
    main()
