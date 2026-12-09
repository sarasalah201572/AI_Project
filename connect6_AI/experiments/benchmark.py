import copy
import time

from game.game_state import GameState
from game.constants import BLACK, WHITE

from ai.heuristics import HEURISTICS
from ai.minimax import find_best_move
from ai.alpha_beta import find_best_move_alpha_beta


# Experiment settings
BOARD_SIZE = 11
DEPTH = 4
RADIUS = 1
MAX_CANDIDATES = 6
TIME_LIMIT = 10.0


def create_test_position():
    """Create the same non-empty position for every experiment."""

    game = GameState(BOARD_SIZE)

    # Black's first move.
    game.play(5, 5)

    # White's two stones.
    game.play(5, 6)
    game.play(6, 6)

    # Black's two stones.
    game.play(4, 5)
    game.play(6, 5)

    # White's two stones.
    game.play(4, 6)
    game.play(7, 6)

    return game


def get_snapshot(game):
    """Save the complete state for comparison after searching."""

    return (
        copy.deepcopy(game.board.grid),
        game.current_player,
        game.stones_left,
        game.winner,
        copy.deepcopy(game.history),
    )


def run_experiment(algorithm, heuristic_name, heuristic_function):
    """Run one algorithm-heuristic combination."""

    game = create_test_position()
    original_state = get_snapshot(game)

    stats = {"nodes": 0}
    start_time = time.perf_counter()

    if algorithm == "Minimax":
        best_move = find_best_move(
            game,
            BLACK,
            depth=DEPTH,
            stats=stats,
            radius=RADIUS,
            max_candidates=MAX_CANDIDATES,
            heuristic=heuristic_function,
        )

    else:
        best_move = find_best_move_alpha_beta(
            game,
            BLACK,
            depth=DEPTH,
            stats=stats,
            radius=RADIUS,
            max_candidates=MAX_CANDIDATES,
            heuristic=heuristic_function,
            time_limit=TIME_LIMIT,
        )

    execution_time = time.perf_counter() - start_time

    # Verify that searching did not modify the original game.
    state_unchanged = get_snapshot(game) == original_state

    return {
        "algorithm": algorithm,
        "heuristic": heuristic_name,
        "best_move": best_move,
        "nodes": stats["nodes"],
        "time": execution_time,
        "state_unchanged": state_unchanged,
    }


def main():
    """Run and display all four experiments."""

    configurations = [
        ("Minimax", "H1", HEURISTICS["heuristic_1"]),
        ("Minimax", "H2", HEURISTICS["heuristic_2"]),
        ("Alpha-Beta", "H1", HEURISTICS["heuristic_1"]),
        ("Alpha-Beta", "H2", HEURISTICS["heuristic_2"]),
    ]

    print("\nConnect-6 AI Benchmark")
    print("=" * 80)
    print(f"Board size: {BOARD_SIZE} x {BOARD_SIZE}")
    print(f"Search depth: {DEPTH} stones")
    print(f"Maximum candidates: {MAX_CANDIDATES}")
    print(f"AI player: Black ({BLACK})")
    print(f"Opponent: White ({WHITE})")

    results = []

    for algorithm, heuristic_name, heuristic_function in configurations:
        print(f"\nRunning {algorithm} + {heuristic_name}...")

        result = run_experiment(
            algorithm,
            heuristic_name,
            heuristic_function,
        )

        results.append(result)

    print("\n" + "=" * 80)
    print(
        f"{'Algorithm':<15}"
        f"{'Heuristic':<12}"
        f"{'Best Move':<15}"
        f"{'Nodes':<12}"
        f"{'Time (s)':<13}"
        f"{'State':<12}"
    )
    print("-" * 80)

    for result in results:
        state_status = (
            "PASS" if result["state_unchanged"] else "FAIL"
        )

        print(
            f"{result['algorithm']:<15}"
            f"{result['heuristic']:<12}"
            f"{str(result['best_move']):<15}"
            f"{result['nodes']:<12}"
            f"{result['time']:<13.6f}"
            f"{state_status:<12}"
        )

    print("\nBenchmark completed.")


if __name__ == "__main__":
    main()
