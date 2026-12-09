import time

from game.board import check_winner
from ai.config import get_search_params
from ai.heuristics import evaluate_board
from ai.minimax import candidate_radius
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
    max_candidates=None
):
    if stats is not None:
        stats["nodes"] += 1
    if deadline is not None and time.time() >= deadline:
        raise SearchTimeout
    if radius is None:
        radius = candidate_radius(len(board))
    if last_move is not None:
        row, col, player = last_move

        if check_winner(board, row, col, player):
            if player == ai_player:
                return 1000000 + depth
            else:
                return -1000000 - depth

    if depth == 0:
        return evaluate_board(board, ai_player)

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
                              max_candidates=None):
    if stats is None:
        stats = {"nodes": 0}
    if radius is None:
        radius = candidate_radius(len(board))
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
            )
        finally:
            board[row][col] = 0

        if score > best_score:
            best_score = score
            best_move = (row, col)

        alpha = max(alpha, best_score)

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