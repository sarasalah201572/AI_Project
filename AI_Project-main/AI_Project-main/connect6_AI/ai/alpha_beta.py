import time

from game.game_state import GameState
from ai.config import get_search_params
from ai.heuristics import evaluate_board
from ai.minimax import candidate_radius
from ai.move_generator import ordered_moves


WIN_SCORE = 1_000_000_000


class SearchTimeout(Exception):
    """Raised when the search exceeds its time limit."""


def alpha_beta(
    game,
    depth,
    alpha,
    beta,
    ai_player,
    stats=None,
    radius=None,
    max_candidates=None,
    heuristic=evaluate_board,
    deadline=None,
):
    """Evaluate a GameState using Alpha-Beta pruning."""

    if stats is not None:
        stats["nodes"] += 1

    if deadline is not None and time.time() >= deadline:
        raise SearchTimeout

    if game.winner is not None:
        if game.winner == ai_player:
            return WIN_SCORE + depth
        return -WIN_SCORE - depth

    if game.is_over():
        return 0

    if depth == 0:
        return heuristic(game.board.grid, ai_player)

    if radius is None:
        radius = candidate_radius(game.n)

    maximizing = game.current_player == ai_player

    moves = ordered_moves(
        game.board.grid,
        game.current_player,
        radius=radius,
        max_candidates=max_candidates,
    )

    if not moves:
        return 0

    if maximizing:
        best_score = float("-inf")

        for row, col in moves:
            game.play(row, col)

            try:
                score = alpha_beta(
                    game,
                    depth - 1,
                    alpha,
                    beta,
                    ai_player,
                    stats,
                    radius,
                    max_candidates,
                    heuristic,
                    deadline,
                )
            finally:
                game.undo()

            best_score = max(best_score, score)
            alpha = max(alpha, best_score)

            if beta <= alpha:
                break

        return best_score

    else:
        best_score = float("inf")

        for row, col in moves:
            game.play(row, col)

            try:
                score = alpha_beta(
                    game,
                    depth - 1,
                    alpha,
                    beta,
                    ai_player,
                    stats,
                    radius,
                    max_candidates,
                    heuristic,
                    deadline,
                )
            finally:
                game.undo()

            best_score = min(best_score, score)
            beta = min(beta, best_score)

            if beta <= alpha:
                break

        return best_score


def find_best_move_alpha_beta(
    game,
    ai_player,
    depth=2,
    stats=None,
    radius=None,
    max_candidates=None,
    heuristic=evaluate_board,
    time_limit=None,
):
    """Find the best move using Alpha-Beta pruning."""

    if not isinstance(game, GameState):
        raise TypeError("game must be a GameState instance")

    if game.current_player != ai_player:
        raise ValueError("It is not the AI player's turn")

    if stats is None:
        stats = {"nodes": 0}

    if radius is None:
        radius = candidate_radius(game.n)

    deadline = None
    if time_limit is not None:
        deadline = time.time() + time_limit

    best_move = None
    best_score = float("-inf")

    moves = ordered_moves(
        game.board.grid,
        game.current_player,
        radius=radius,
        max_candidates=max_candidates,
    )

    for row, col in moves:
        if deadline is not None and time.time() >= deadline:
            raise SearchTimeout

        game.play(row, col)

        try:
            score = alpha_beta(
                game,
                depth - 1,
                float("-inf"),
                float("inf"),
                ai_player,
                stats,
                radius,
                max_candidates,
                heuristic,
                deadline,
            )
        finally:
            game.undo()

        if score > best_score:
            best_score = score
            best_move = (row, col)

    return best_move


def iterative_deepening(
    game,
    ai_player,
    max_depth,
    stats=None,
    radius=None,
    max_candidates=None,
    heuristic=evaluate_board,
    time_limit=2.0,
):
    """Search progressively deeper until the time limit is reached."""

    if not isinstance(game, GameState):
        raise TypeError("game must be a GameState instance")

    if stats is None:
        stats = {"nodes": 0}

    start_time = time.time()
    deadline = start_time + time_limit

    best_move = None

    for depth in range(1, max_depth + 1):
        if time.time() >= deadline:
            break

        try:
            move = find_best_move_alpha_beta(
                game,
                ai_player,
                depth=depth,
                stats=stats,
                radius=radius,
                max_candidates=max_candidates,
                heuristic=heuristic,
                time_limit=max(0, deadline - time.time()),
            )

            if move is not None:
                best_move = move

        except SearchTimeout:
            break

    return best_move


def find_best_move_adaptive(
    game,
    ai_player,
    stats=None,
    heuristic=evaluate_board,
):
    """Choose search settings according to the board size."""

    if not isinstance(game, GameState):
        raise TypeError("game must be a GameState instance")

    params = get_search_params(game.n)

    return iterative_deepening(
        game,
        ai_player,
        max_depth=params.depth,
        stats=stats,
        radius=params.candidate_radius,
        max_candidates=params.max_candidates,
        heuristic=heuristic,
        time_limit=params.time_limit,
    )

        return candidates[0] if candidates else None
