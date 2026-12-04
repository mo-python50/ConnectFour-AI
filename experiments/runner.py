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
MCTS_GAMES = 5
FINAL_GAMES = 10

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
            t = time.perf_counter()
            move = agents[player].choose_move(game)
            times[player] += time.perf_counter() - t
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
    for g in games:
        if g["winner"] == "Draw":
            if name in (g["yellow"], g["red"]):
                total += 0.5
        elif g["winner"] == "Yellow" and g["yellow"] == name:

        
            total = total+  1
        elif g["winner"] == "Red" and g["red"] == name:
            total += 1
    return total


def best(names, games):
    return max(reversed(names), key=lambda n: points(n, games))


def experiment_a():
    games = []
    for d1 in DEPTHS:
        for d2 in DEPTHS:
            games.append(play_game("A", AlphaBetaAgent(d1), AlphaBetaAgent(d2)))
    return games


def experiment_b():
    games = []
    seed = 0
    for s1 in SIMULATIONS:
        for s2 in SIMULATIONS:
            for i in range(MCTS_GAMES):
                      seed += 1
                games.append(play_game("B", MCTSAgent(s1, seed=seed), MCTSAgent(s2, seed=seed + 1000)))


  
    return games




def experiment_c(depth, sims):

  
    for i in range(FINAL_GAMES):
        if i % 2 == 0:
            play_game("C", AlphaBetaAgent(depth), MCTSAgent(sims, seed=i))
        else:
            play_game("C", MCTSAgent(sims, seed=i), AlphaBetaAgent(depth))


def summary():
    print("\nSummary")
    print(f"{'experiment':<11}{'agent':<18}{'games':>6}{'wins':>6}
    {'draws':>6}{'losses':>7}{'avg move (s)':>14}")
    keys = []

  
            for r in rows:
                for side in ("yellow", "red"):
                    if (r["experiment"], r[side]) not in keys:
                        keys.append((r["experiment"], r[side]))
        for exp, name in keys:

          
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
      best_ab = best([f"AlphaBeta(k={d})" for d in DEPTHS], games_a)
      best_mcts = best([f"MCTS(s={s})" for s in SIMULATIONS], games_b)
      print(f"\nBest Alpha-Beta: {best_ab}")
    print()
      print(f"Best MCTS: {best_mcts}\n")
    depth = int(best_ab.split("=")[1].rstrip(")"))
      sims = int(best_mcts.split("=")[1].rstrip(")"))
      experiment_c(depth, sims)
  
      summary()

    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.csv")
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
          writer.writeheader()
        writer.writerows(rows)
    print(f"\nSaved {path}")
if __name__ == "__main__":
    main()
