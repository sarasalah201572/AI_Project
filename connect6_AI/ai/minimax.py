"""Plain Minimax search with adaptive candidate generation.

The module exposes two levels of API:

* ``find_best_move`` / ``minimax`` -- the original one-stone-per-ply search
  kept for the GUI and legacy tests.
* ``find_best_move_pair`` / ``minimax_turn`` -- Connect-6 turn search where
  each level places a pair of stones (except the opening single stone).
"""

from game.board import check_winner
from ai.heuristics import HEURISTIC_WIN_SCORE, evaluate_board, heuristic_1


WIN_CANDIDATE_BONUS = 1_000_000


def _candidate_priority(board, row, col):
    """Cheap deterministic score used when candidates must be capped.

    Tactical moves (an immediate win for either player) are always kept; the
    remaining ordering is based on proximity to nearby stones.
    """
    priority = 0

    for player in (1, 2):
        board[row][col] = player
        try:
            if check_winner(board, row, col, player):
                priority += WIN_CANDIDATE_BONUS
        finally:
            board[row][col] = 0

    size = len(board)
    for dr in (-2, -1, 0, 1, 2):
        for dc in (-2, -1, 0, 1, 2):
            if dr == 0 and dc == 0:
                continue
            r, c = row + dr, col + dc
            if 0 <= r < size and 0 <= c < size and board[r][c] != 0:
                priority += 3 - max(abs(dr), abs(dc))

    return priority


def get_valid_moves(board, radius=1, max_candidates=None):
    """Return empty cells within Chebyshev ``radius`` of an existing stone.

    With no ``max_candidates`` this keeps the original behaviour (every
    candidate, sorted).  When a cap is supplied the best-scoring candidates
    are retained deterministically.  An empty list is only possible on a full
    board.
    """
    if isinstance(radius, bool) or not isinstance(radius, int) or radius < 1:
        raise ValueError("radius must be a positive integer")
    if max_candidates is not None and (
        isinstance(max_candidates, bool)
        or not isinstance(max_candidates, int)
        or max_candidates < 1
    ):
        raise ValueError("max_candidates must be a positive integer or None")

    size = len(board)
    moves = set()
    occupied = []

    for row in range(size):
        for col in range(size):
            if board[row][col] != 0:
                occupied.append((row, col))

    if not occupied:
        center = size // 2
        return [(center, center)]

    for row, col in occupied:
        for dr in range(-radius, radius + 1):
            for dc in range(-radius, radius + 1):

                if dr == 0 and dc == 0:
                    continue

                new_row = row + dr
                new_col = col + dc

                if (
                    0 <= new_row < size
                    and 0 <= new_col < size
                    and board[new_row][new_col] == 0
                ):
                    moves.add((new_row, new_col))

    # Isolated groups can leave the radius neighbourhood empty while the
    # board still has space; fall back to all empty cells in that case.
    if not moves and len(occupied) < size * size:
        moves = {
            (row, col)
            for row in range(size)
            for col in range(size)
            if board[row][col] == 0
        }

    ordered = sorted(moves)
    if max_candidates is None or len(ordered) <= max_candidates:
        return ordered

    scored = [
        (_candidate_priority(board, row, col), row, col)
        for row, col in ordered
    ]
    scored.sort(key=lambda item: (-item[0], item[1], item[2]))
    return [(row, col) for _, row, col in scored[:max_candidates]]


def candidate_radius(size):
    """Use a wider candidate neighbourhood on small boards (legacy policy)."""
    return 2 if size <= 10 else 1


def minimax(
    board,
    depth,
    is_maximizing,
    ai_player,
    last_move=None,
    stats=None,
    radius=1,
    max_candidates=None,
    heuristic=None,
):
    if stats is not None:
        stats["nodes"] += 1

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

    from ai.move_generator import ordered_moves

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

            score = minimax(
                board,
                depth - 1,
                False,
                ai_player,
                (row, col, ai_player),
                stats,
                radius,
                max_candidates,
                heuristic,
            )

            board[row][col] = 0

            best_score = max(best_score, score)

        return best_score

    else:
        best_score = float("inf")
        opponent = 3 - ai_player

        for row, col in valid_moves:
            board[row][col] = opponent

            score = minimax(
                board,
                depth - 1,
                True,
                ai_player,
                (row, col, opponent),
                stats,
                radius,
                max_candidates,
                heuristic,
            )

            board[row][col] = 0

            best_score = min(best_score, score)

        return best_score


def find_best_move(
    board, ai_player, depth=2, stats=None, radius=None, max_candidates=None,
    heuristic=None,
):
    if stats is None:
        stats = {"nodes": 0}
    if radius is None:
        radius = candidate_radius(len(board))

    best_score = float("-inf")
    best_move = None

    from ai.move_generator import ordered_moves

    for row, col in ordered_moves(
        board, ai_player, radius=radius, max_candidates=max_candidates
    ):

        board[row][col] = ai_player

        score = minimax(
            board,
            depth - 1,
            False,
            ai_player,
            (row, col, ai_player),
            stats,
            radius,
            max_candidates,
            heuristic,
        )

        board[row][col] = 0

        if score > best_score:
            best_score = score
            best_move = (row, col)

    return best_move


# ----------------------------------------------------------------------
# Connect-6 turn search: one level == one turn == two stones
# ----------------------------------------------------------------------
def _grid(board):
    """Return the raw nested list for a Board or plain grid."""
    return board.grid if hasattr(board, "grid") else board


def _terminal_score(winner, ai_player, depth):
    """Score a finished line.  Positive when ``ai_player`` won."""
    if winner == ai_player:
        return HEURISTIC_WIN_SCORE + depth
    return -HEURISTIC_WIN_SCORE - depth


def minimax_turn(
    board,
    depth,
    is_maximizing,
    ai_player,
    last_stones=None,
    stats=None,
    radius=1,
    max_candidates=None,
    max_pairs=None,
    heuristic=None,
):
    """Plain Minimax where each recursion level is one Connect-6 turn.

    ``depth`` is therefore counted in turns, not stones.  A turn places two
    stones; the game ends immediately if either stone completes six in a
    row.  A board with no stones gets the single-stone opening move.
    """
    grid = _grid(board)
    if stats is not None:
        stats["nodes"] += 1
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
                    score = minimax_turn(
                        grid,
                        depth - 1,
                        False,
                        ai_player,
                        [(r, c, player) for r, c in placed],
                        stats,
                        radius,
                        max_candidates,
                        max_pairs,
                        heuristic,
                    )
            finally:
                undo_turn_move(grid, placed)
            best_score = max(best_score, score)
        return best_score

    best_score = float("inf")
    for stones in moves:
        placed = apply_turn_move(grid, stones, player)
        try:
            if placed and check_winner(grid, *placed[-1], player):
                score = _terminal_score(player, ai_player, depth)
            else:
                score = minimax_turn(
                    grid,
                    depth - 1,
                    True,
                    ai_player,
                    [(r, c, player) for r, c in placed],
                    stats,
                    radius,
                    max_candidates,
                    max_pairs,
                    heuristic,
                )
        finally:
            undo_turn_move(grid, placed)
        best_score = min(best_score, score)
    return best_score


def find_best_move_pair(
    board,
    ai_player,
    depth=2,
    stats=None,
    radius=None,
    max_candidates=None,
    max_pairs=None,
    heuristic=None,
    return_score=False,
):
    """Return the best Connect-6 turn move for ``ai_player``.

    The result is a tuple of stone coordinates: one stone on an empty board
    (the opening move), otherwise two stones.  With ``return_score=True`` the
    result is ``(move, score)``; this is used by the benchmarks and by the
    Minimax/Alpha-Beta equivalence test.
    """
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

    best_move = None
    best_score = float("-inf")

    for stones in moves:
        placed = apply_turn_move(grid, stones, ai_player)
        try:
            if placed and check_winner(grid, *placed[-1], ai_player):
                score = _terminal_score(ai_player, ai_player, depth)
            else:
                score = minimax_turn(
                    grid,
                    depth - 1,
                    False,
                    ai_player,
                    [(r, c, ai_player) for r, c in placed],
                    stats,
                    radius,
                    max_candidates,
                    max_pairs,
                    heuristic,
                )
        finally:
            undo_turn_move(grid, placed)

        if score > best_score:
            best_score = score
            best_move = stones

    if return_score:
        return best_move, best_score
    return best_move
