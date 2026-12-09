import time

from game.board import check_winner
from ai.config import get_search_params
from ai.heuristics import HEURISTIC_WIN_SCORE, evaluate_board, heuristic_1
from ai.minimax import _grid, _terminal_score, candidate_radius
from ai.move_generator import ordered_moves


class SearchTimeout(Exception):
    """Raised when the search exceeds its deadline."""


def alpha_beta(
    board,
    depth,
    alpha,
    beta,
    is_maximizing,
    ai_player,
    last_move=None,
    stats=None,
    radius=None,
    deadline=None,
    max_candidates=None,
    heuristic=None,
):
    if stats is not None:
        stats["nodes"] += 1
    if deadline is not None and time.time() >= deadline:
        raise SearchTimeout
    if radius is None:
        radius = candidate_radius(len(board))
    if heuristic is None:
        heuristic = evaluate_board
    if last_move is not None:
        row, col, player = last_move

        if check_winner(board, row, col, player):
            if player == ai_player:
                return 1000000 + depth
            else:
                return -1000000 - depth

    if depth == 0:
        return heuristic(board, ai_player)

    player = ai_player if is_maximizing else 3 - ai_player
    valid_moves = ordered_moves(
        board, player, radius=radius, max_candidates=max_candidates
    )

    if not valid_moves:
        return 0

    if is_maximizing:
        best_score = float("-inf")

        for row, col in valid_moves:
            board[row][col] = ai_player

            try:
                score = alpha_beta(
                    board,
                    depth - 1,
                    alpha,
                    beta,
                    False,
                    ai_player,
                    (row, col, ai_player),
                    stats,
                    radius,
                    deadline,
                    max_candidates,
                    heuristic,
                )
            finally:
                board[row][col] = 0

            best_score = max(best_score, score)

            alpha = max(alpha, best_score)

            if alpha >= beta:
                break

        return best_score
    else:
        best_score = float("inf")

        opponent = 3 - ai_player

        for row, col in valid_moves:
            board[row][col] = opponent

            try:
                score = alpha_beta(
                    board,
                    depth - 1,
                    alpha,
                    beta,
                    True,
                    ai_player,
                    (row, col, opponent),
                    stats,
                    radius,
                    deadline,
                    max_candidates,
                    heuristic,
                )
            finally:
                board[row][col] = 0

            best_score = min(best_score, score)

            beta = min(beta, best_score)

            if alpha >= beta:
                break

        return best_score



def find_best_move_alpha_beta(board, ai_player, depth=2, stats=None,
                              radius=None, deadline=None,
                              max_candidates=None, heuristic=None):
    if stats is None:
        stats = {"nodes": 0}
    if radius is None:
        radius = candidate_radius(len(board))
    if heuristic is None:
        heuristic = evaluate_board
    best_score = float("-inf")
    best_move = None

    alpha = float("-inf")
    beta = float("inf")

    for row, col in ordered_moves(
        board, ai_player, radius=radius, max_candidates=max_candidates
    ):

        if deadline is not None and time.time() >= deadline:
            raise SearchTimeout

        board[row][col] = ai_player

        try:
            score = alpha_beta(
                board,
                depth - 1,
                alpha,
                beta,
                False,
                ai_player,
                (row, col, ai_player),
                stats,
                radius,
                deadline,
                max_candidates,
                heuristic,
            )
        finally:
            board[row][col] = 0

        if score > best_score:
            best_score = score
            best_move = (row, col)

        alpha = max(alpha, best_score)

    return best_move


# ----------------------------------------------------------------------
# Connect-6 turn search: one level == one turn == two stones
# ----------------------------------------------------------------------
def alpha_beta_turn(
    board,
    depth,
    alpha,
    beta,
    is_maximizing,
    ai_player,
    last_stones=None,
    stats=None,
    radius=None,
    deadline=None,
    max_candidates=None,
    max_pairs=None,
    heuristic=None,
):
    """Alpha-Beta counterpart of :func:`ai.minimax.minimax_turn`."""
    grid = _grid(board)
    if stats is not None:
        stats["nodes"] += 1
    if deadline is not None and time.time() >= deadline:
        raise SearchTimeout
    if radius is None:
        radius = candidate_radius(len(grid))
    if heuristic is None:
        heuristic = heuristic_1

    if last_stones:
        for row, col, player in last_stones:
            if check_winner(grid, row, col, player):
                return _terminal_score(player, ai_player, depth)

    if depth == 0:
        return heuristic(grid, ai_player)

    from ai.move_generator import (
        apply_turn_move,
        generate_turn_moves,
        undo_turn_move,
    )

    player = ai_player if is_maximizing else 3 - ai_player
    moves = generate_turn_moves(
        grid,
        player,
        radius=radius,
        max_candidates=max_candidates,
        max_pairs=max_pairs,
    )
    if not moves:
        return 0

    if is_maximizing:
        best_score = float("-inf")
        for stones in moves:
            placed = apply_turn_move(grid, stones, player)
            try:
                if placed and check_winner(grid, *placed[-1], player):
                    score = _terminal_score(player, ai_player, depth)
                else:
                    score = alpha_beta_turn(
                        grid,
                        depth - 1,
                        alpha,
                        beta,
                        False,
                        ai_player,
                        [(r, c, player) for r, c in placed],
                        stats,
                        radius,
                        deadline,
                        max_candidates,
                        max_pairs,
                        heuristic,
                    )
            finally:
                undo_turn_move(grid, placed)
            best_score = max(best_score, score)
            alpha = max(alpha, best_score)
            if alpha >= beta:
                break
        return best_score

    best_score = float("inf")
    for stones in moves:
        placed = apply_turn_move(grid, stones, player)
        try:
            if placed and check_winner(grid, *placed[-1], player):
                score = _terminal_score(player, ai_player, depth)
            else:
                score = alpha_beta_turn(
                    grid,
                    depth - 1,
                    alpha,
                    beta,
                    True,
                    ai_player,
                    [(r, c, player) for r, c in placed],
                    stats,
                    radius,
                    deadline,
                    max_candidates,
                    max_pairs,
                    heuristic,
                )
        finally:
            undo_turn_move(grid, placed)
        best_score = min(best_score, score)
        beta = min(beta, best_score)
        if alpha >= beta:
            break
    return best_score


def find_best_move_pair_alpha_beta(
    board,
    ai_player,
    depth=2,
    stats=None,
    radius=None,
    deadline=None,
    max_candidates=None,
    max_pairs=None,
    heuristic=None,
    return_score=False,
):
    """Return the best Connect-6 turn move using Alpha-Beta pruning."""
    if depth < 1:
        raise ValueError("depth must be at least 1")
    grid = _grid(board)
    if stats is None:
        stats = {"nodes": 0}
    if radius is None:
        radius = candidate_radius(len(grid))
    if heuristic is None:
        heuristic = heuristic_1

    from ai.move_generator import (
        apply_turn_move,
        generate_turn_moves,
        undo_turn_move,
    )

    moves = generate_turn_moves(
        grid,
        ai_player,
        radius=radius,
        max_candidates=max_candidates,
        max_pairs=max_pairs,
    )
    if not moves:
        return (None, None) if return_score else None

    alpha = float("-inf")
    beta = float("inf")
    best_move = None
    best_score = float("-inf")

    for stones in moves:
        if deadline is not None and time.time() >= deadline:
            raise SearchTimeout

        placed = apply_turn_move(grid, stones, ai_player)
        try:
            if placed and check_winner(grid, *placed[-1], ai_player):
                score = _terminal_score(ai_player, ai_player, depth)
            else:
                score = alpha_beta_turn(
                    grid,
                    depth - 1,
                    alpha,
                    beta,
                    False,
                    ai_player,
                    [(r, c, ai_player) for r, c in placed],
                    stats,
                    radius,
                    deadline,
                    max_candidates,
                    max_pairs,
                    heuristic,
                )
        finally:
            undo_turn_move(grid, placed)

        if score > best_score:
            best_score = score
            best_move = stones
        alpha = max(alpha, best_score)

    if return_score:
        return best_move, best_score
    return best_move


def iterative_deepening(board, player, time_limit=2.0, max_depth=8,
                        stats=None):
    """Search deeper and deeper, returning the last fully completed result.

    A shallow fallback is available immediately in case the time limit is
    exhausted before the first depth finishes.
    """
    deadline = time.time() + time_limit
    candidates = ordered_moves(board, player)
    best_move = candidates[0] if candidates else None

    for depth in range(1, max_depth + 1):
        try:
            move = find_best_move_alpha_beta(
                board,
                player,
                depth=depth,
                stats=stats,
                deadline=deadline,
            )
        except SearchTimeout:
            break
        if move is not None:
            best_move = move

    return best_move


def find_best_move_adaptive(board, player):
    """Choose a move using the settings for ``len(board)``.

    Falls back to the top ordered candidate if the time limit expires before
    a full search completes, and returns ``None`` on a full board.
    """
    params = get_search_params(len(board))
    deadline = time.time() + params.time_limit

    try:
        return find_best_move_alpha_beta(
            board,
            player,
            depth=params.depth,
            radius=params.candidate_radius,
            max_candidates=params.max_candidates,
            deadline=deadline,
        )
    except SearchTimeout:
        candidates = ordered_moves(
            board,
            player,
            radius=params.candidate_radius,
            max_candidates=params.max_candidates,
        )
        return candidates[0] if candidates else None