"""Plain Minimax search with adaptive candidate generation."""

from game.board import check_winner
from ai.heuristics import evaluate_board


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
):
    if stats is not None:
        stats["nodes"] += 1

    if last_move is not None:
        row, col, player = last_move

        if check_winner(board, row, col, player):
            if player == ai_player:
                return 1000000 + depth
            else:
                return -1000000 - depth

    if depth == 0:
        return evaluate_board(board, ai_player)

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
            )

            board[row][col] = 0

            best_score = min(best_score, score)

        return best_score


def find_best_move(
    board, ai_player, depth=2, stats=None, radius=None, max_candidates=None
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
        )

        board[row][col] = 0

        if score > best_score:
            best_score = score
            best_move = (row, col)

    return best_move
