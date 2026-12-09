"""Benchmarks and heuristic comparisons for the Connect-6 AI.

Run directly::

    python -m experiments.benchmark
    python experiments/benchmark.py

The script performs two independent experiments:

1. All four algorithm/heuristic combinations (Minimax or Alpha-Beta with
   Heuristic 1 or Heuristic 2) on the same position and depth.
2. Heuristic 1 vs Heuristic 2 self-play matches using the same algorithm
   (Alpha-Beta) and depth, reporting wins/losses/draws, average time per
   move and nodes expanded.
"""

import time

from ai.alpha_beta import find_best_move_pair_alpha_beta
from ai.heuristics import heuristic_1, heuristic_2
from ai.minimax import find_best_move_pair
from game.board import Board
from game.constants import BLACK, WHITE
from game.rules import check_win


DEFAULT_DEPTH = 2
DEFAULT_BOARD_SIZE = 8
DEFAULT_MAX_CANDIDATES = 6
DEFAULT_MAX_PAIRS = 12


def make_benchmark_position(n=DEFAULT_BOARD_SIZE):
    """Return a small, non-terminal mid-game position."""
    board = Board(n)
    stones = [
        (3, 3, BLACK),
        (4, 4, WHITE),
        (2, 5, BLACK),
        (5, 3, WHITE),
        (4, 2, WHITE),
    ]
    for row, col, player in stones:
        board.place(row, col, player)
    return board


def _run_algorithm(algorithm, board, player, depth, heuristic, **kwargs):
    stats = {"nodes": 0}
    start = time.perf_counter()
    if algorithm == "minimax":
        move, score = find_best_move_pair(
            board,
            player,
            depth=depth,
            stats=stats,
            heuristic=heuristic,
            return_score=True,
            **kwargs,
        )
    else:
        move, score = find_best_move_pair_alpha_beta(
            board,
            player,
            depth=depth,
            stats=stats,
            heuristic=heuristic,
            return_score=True,
            **kwargs,
        )
    elapsed = time.perf_counter() - start
    return move, score, stats["nodes"], elapsed


def benchmark_combinations(
    depth=DEFAULT_DEPTH,
    n=DEFAULT_BOARD_SIZE,
    max_candidates=DEFAULT_MAX_CANDIDATES,
    max_pairs=DEFAULT_MAX_PAIRS,
):
    """Run all four algorithm/heuristic combinations on one position."""
    position = make_benchmark_position(n)
    combinations = [
        ("Minimax + Heuristic 1", "minimax", heuristic_1),
        ("Minimax + Heuristic 2", "minimax", heuristic_2),
        ("Alpha-Beta + Heuristic 1", "alpha_beta", heuristic_1),
        ("Alpha-Beta + Heuristic 2", "alpha_beta", heuristic_2),
    ]

    print("=" * 78)
    print(
        f"Algorithm/heuristic combinations (board {n}x{n}, depth {depth}, "
        f"max_candidates={max_candidates}, max_pairs={max_pairs})"
    )
    print("=" * 78)
    print(f"{'Combination':<28}{'Move':<24}{'Score':>12}{'Nodes':>9}{'Time':>10}")
    print("-" * 78)

    results = []
    for label, algorithm, heuristic in combinations:
        board = position.copy()
        move, score, nodes, elapsed = _run_algorithm(
            algorithm,
            board,
            WHITE,
            depth,
            heuristic,
            max_candidates=max_candidates,
            max_pairs=max_pairs,
        )
        results.append((label, move, score, nodes, elapsed))
        print(
            f"{label:<28}{str(move):<24}{score:>12}{nodes:>9}"
            f"{elapsed * 1000:>9.1f}ms"
        )
    print()
    return results


def play_game(
    black_heuristic,
    white_heuristic,
    depth=DEFAULT_DEPTH,
    n=DEFAULT_BOARD_SIZE,
    max_candidates=DEFAULT_MAX_CANDIDATES,
    max_pairs=DEFAULT_MAX_PAIRS,
    max_turns=80,
):
    """Play one Alpha-Beta self-play game.

    Returns ``(winner, stats)`` where ``stats`` is keyed by ``BLACK`` and
    ``WHITE`` and contains total nodes, move count and elapsed time.
    """
    board = Board(n)
    player = BLACK
    winner = None
    stats = {
        BLACK: {"nodes": 0, "moves": 0, "time": 0.0},
        WHITE: {"nodes": 0, "moves": 0, "time": 0.0},
    }

    for _ in range(max_turns):
        if board.is_full():
            break
        heuristic = black_heuristic if player == BLACK else white_heuristic
        turn_stats = {"nodes": 0}
        start = time.perf_counter()
        move = find_best_move_pair_alpha_beta(
            board,
            player,
            depth=depth,
            stats=turn_stats,
            heuristic=heuristic,
            max_candidates=max_candidates,
            max_pairs=max_pairs,
        )
        elapsed = time.perf_counter() - start

        stats[player]["nodes"] += turn_stats["nodes"]
        stats[player]["moves"] += 1
        stats[player]["time"] += elapsed

        if not move:
            break

        for row, col in move:
            if not board.is_empty(row, col):
                # Defensive: a malformed move should never be produced.
                raise RuntimeError(f"duplicate stone {(row, col)} in {move}")
            board.place(row, col, player)
            if check_win(board, row, col, player):
                winner = player
                break
        if winner is not None:
            break
        player = WHITE if player == BLACK else BLACK

    return winner, stats


def compare_heuristics(
    depth=DEFAULT_DEPTH,
    n=DEFAULT_BOARD_SIZE,
    max_candidates=DEFAULT_MAX_CANDIDATES,
    max_pairs=DEFAULT_MAX_PAIRS,
):
    """Play H1 vs H2 from both colours and report aggregate statistics."""
    name_by_function = {
        heuristic_1: "Heuristic 1",
        heuristic_2: "Heuristic 2",
    }
    results = {
        "Heuristic 1": {
            "wins": 0,
            "losses": 0,
            "draws": 0,
            "nodes": 0,
            "moves": 0,
            "time": 0.0,
        },
        "Heuristic 2": {
            "wins": 0,
            "losses": 0,
            "draws": 0,
            "nodes": 0,
            "moves": 0,
            "time": 0.0,
        },
    }

    matches = [
        (heuristic_1, heuristic_2),
        (heuristic_2, heuristic_1),
    ]
    print("=" * 78)
    print(
        f"Heuristic 1 vs Heuristic 2 self-play "
        f"(Alpha-Beta, board {n}x{n}, depth {depth})"
    )
    print("=" * 78)

    for game_number, (black_h, white_h) in enumerate(matches, start=1):
        black_name = name_by_function[black_h]
        white_name = name_by_function[white_h]
        winner, stats = play_game(
            black_h,
            white_h,
            depth=depth,
            n=n,
            max_candidates=max_candidates,
            max_pairs=max_pairs,
        )

        if winner == BLACK:
            results[black_name]["wins"] += 1
            results[white_name]["losses"] += 1
            outcome = f"{black_name} (Black) wins"
        elif winner == WHITE:
            results[white_name]["wins"] += 1
            results[black_name]["losses"] += 1
            outcome = f"{white_name} (White) wins"
        else:
            results[black_name]["draws"] += 1
            results[white_name]["draws"] += 1
            outcome = "draw"

        print(
            f"Game {game_number}: Black={black_name}, White={white_name} "
            f"-> {outcome}"
        )

        for colour, name in ((BLACK, black_name), (WHITE, white_name)):
            results[name]["nodes"] += stats[colour]["nodes"]
            results[name]["moves"] += stats[colour]["moves"]
            results[name]["time"] += stats[colour]["time"]

    print("-" * 78)
    print(
        f"{'Heuristic':<14}{'W':>4}{'L':>4}{'D':>4}{'Moves':>8}"
        f"{'Nodes':>10}{'Avg nodes':>12}{'Avg ms/move':>14}"
    )
    for name in ("Heuristic 1", "Heuristic 2"):
        data = results[name]
        moves = max(1, data["moves"])
        print(
            f"{name:<14}{data['wins']:>4}{data['losses']:>4}{data['draws']:>4}"
            f"{data['moves']:>8}{data['nodes']:>10}"
            f"{data['nodes'] / moves:>12.1f}"
            f"{data['time'] / moves * 1000:>13.1f}ms"
        )
    print()
    return results


def main():
    benchmark_combinations()
    compare_heuristics()


if __name__ == "__main__":
    main()
