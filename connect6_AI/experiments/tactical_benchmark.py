
import copy
import time

from game.game_state import GameState
from game.constants import BLACK, WHITE

from ai.heuristics import HEURISTICS
from ai.minimax import find_best_move
from ai.alpha_beta import find_best_move_alpha_beta


BOARD_SIZE = 10
DEPTH = 2
RADIUS = 1
MAX_CANDIDATES = 8
TIME_LIMIT = 10.0


def create_game(board, current_player=WHITE):
    game = GameState(len(board))
    game.board.grid = [row[:] for row in board]
    game.current_player = current_player
    game.stones_left = 2
    return game


def create_winning_position():
    board = [[0] * BOARD_SIZE for _ in range(BOARD_SIZE)]
    board[5][2:7] = [WHITE] * 5
    return create_game(board)


def create_blocking_position():
    board = [[0] * BOARD_SIZE for _ in range(BOARD_SIZE)]
    board[5][1:6] = [BLACK] * 5
    return create_game(board)


def create_winning_vs_blocking_position():
    board = [[0] * BOARD_SIZE for _ in range(BOARD_SIZE)]

    board[2][2:7] = [WHITE] * 5
    board[6][2:7] = [BLACK] * 5

    return create_game(board)


SCENARIOS = {
    "Winning": create_winning_position,
    "Blocking": create_blocking_position,
    "Winning vs Blocking": create_winning_vs_blocking_position,
}


def get_snapshot(game):
    return (
        copy.deepcopy(game.board.grid),
        game.current_player,
        game.stones_left,
        game.winner,
        copy.deepcopy(game.history),
    )


def search_move(algorithm, game, heuristic, stats):
    if algorithm == "Minimax":
        return find_best_move(
            game,
            ai_player=WHITE,
            depth=DEPTH,
            stats=stats,
            radius=RADIUS,
            max_candidates=MAX_CANDIDATES,
            heuristic=heuristic,
        )

    return find_best_move_alpha_beta(
        game,
        ai_player=WHITE,
        depth=DEPTH,
        stats=stats,
        radius=RADIUS,
        max_candidates=MAX_CANDIDATES,
        heuristic=heuristic,
        time_limit=TIME_LIMIT,
    )


def run_experiment(scenario_name, create_position, algorithm, heuristic_name, heuristic):
    game = create_position()

    stats = {"nodes": 0}
    start_time = time.perf_counter()

    before_first_search = get_snapshot(game)
    first_move = search_move(algorithm, game, heuristic, stats)

    state_unchanged = get_snapshot(game) == before_first_search

    second_move = None

    if first_move is not None:
        game.play(*first_move)

        if not game.is_over() and game.current_player == WHITE:
            before_second_search = get_snapshot(game)

            second_move = search_move(
                algorithm, game, heuristic, stats
            )

            state_unchanged = (
                state_unchanged
                and get_snapshot(game) == before_second_search
            )

    elapsed = time.perf_counter() - start_time

    return {
        "scenario": scenario_name,
        "algorithm": algorithm,
        "heuristic": heuristic_name,
        "first_move": first_move,
        "second_move": second_move,
        "nodes": stats["nodes"],
        "time": elapsed,
        "state_unchanged": state_unchanged,
    }


def main():
    configurations = [
        ("Minimax", "H1", HEURISTICS["heuristic_1"]),
        ("Minimax", "H2", HEURISTICS["heuristic_2"]),
        ("Alpha-Beta", "H1", HEURISTICS["heuristic_1"]),
        ("Alpha-Beta", "H2", HEURISTICS["heuristic_2"]),
    ]

    results = []

    print("\nCONNECT-6 TACTICAL BENCHMARK")
    print("=" * 105)
    print(f"Board: {BOARD_SIZE}x{BOARD_SIZE}")
    print(f"Depth: {DEPTH}")
    print(f"Maximum candidates: {MAX_CANDIDATES}")

    for scenario_name, create_position in SCENARIOS.items():
        print(f"\nScenario: {scenario_name}")
        print("-" * 105)

        for algorithm, heuristic_name, heuristic in configurations:
            result = run_experiment(
                scenario_name,
                create_position,
                algorithm,
                heuristic_name,
                heuristic,
            )

            results.append(result)

            print(
                f"{algorithm:<12} "
                f"{heuristic_name:<5} "
                f"First: {str(result['first_move']):<12} "
                f"Second: {str(result['second_move']):<12} "
                f"Nodes: {result['nodes']:<8} "
                f"Time: {result['time']:.4f}s "
                f"State: {'PASS' if result['state_unchanged'] else 'FAIL'}"
            )

    print("\n" + "=" * 105)
    print("BENCHMARK SUMMARY")
    print("=" * 105)

    print(
        f"{'Scenario':<23}"
        f"{'Algorithm':<13}"
        f"{'Heuristic':<11}"
        f"{'First Move':<14}"
        f"{'Second Move':<14}"
        f"{'Nodes':<10}"
        f"{'Time':<12}"
        f"{'State':<8}"
    )

    for result in results:
        print(
            f"{result['scenario']:<23}"
            f"{result['algorithm']:<13}"
            f"{result['heuristic']:<11}"
            f"{str(result['first_move']):<14}"
            f"{str(result['second_move']):<14}"
            f"{result['nodes']:<10}"
            f"{result['time']:<12.4f}"
            f"{'PASS' if result['state_unchanged'] else 'FAIL':<8}"
        )

    print("\nBenchmark completed.")


if __name__ == "__main__":
    main()
