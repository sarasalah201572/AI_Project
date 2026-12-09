from game.constants import BLACK, WHITE
from game.game_state import GameState
from ai.heuristics import evaluate_board


WIN_SCORE = 1_000_000_000

def candidate_radius(size):
    """Use a wider candidate neighbourhood on small boards."""
    return 2 if size <= 10 else 1

def get_valid_moves(board, radius=1, max_candidates=None):
    """Generate empty cells near existing stones."""

    if radius < 1:
        raise ValueError("radius must be at least 1")

    if max_candidates is not None and max_candidates < 1:
        raise ValueError("max_candidates must be positive")

    size = len(board)
    occupied = [
        (r, c)
        for r in range(size)
        for c in range(size)
        if board[r][c] != 0
    ]

    if not occupied:
        center = size // 2
        return [(center, center)]

    candidates = set()

    for row, col in occupied:
        for dr in range(-radius, radius + 1):
            for dc in range(-radius, radius + 1):
                r = row + dr
                c = col + dc

                if (
                    0 <= r < size
                    and 0 <= c < size
                    and board[r][c] == 0
                ):
                    candidates.add((r, c))

    if not candidates:
        candidates = {
            (r, c)
            for r in range(size)
            for c in range(size)
            if board[r][c] == 0
        }

    def proximity(move):
        row, col = move
        return sum(
            1
            for r in range(max(0, row - 1), min(size, row + 2))
            for c in range(max(0, col - 1), min(size, col + 2))
            if board[r][c] != 0
        )

    ordered = sorted(
        candidates,
        key=lambda move: (-proximity(move), move[0], move[1]),
    )

    if max_candidates is not None:
        ordered = ordered[:max_candidates]

    return ordered


def _get_grid(game):
    return game.board.grid


def _get_moves(game, radius, max_candidates):
    from ai.move_generator import ordered_moves
    moves = ordered_moves(
        _get_grid(game),
        game.current_player,
        radius=radius,
        max_candidates=max_candidates,
    )

    return moves


def minimax(
    game,
    depth,
    ai_player,
    stats=None,
    radius=None,
    max_candidates=None,
    heuristic=evaluate_board,
):
    """Return the best evaluation for the current game state."""
    if stats is not None:
        stats["nodes"] += 1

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

    valid_moves = _get_moves(game, radius, max_candidates)

    if not valid_moves:
        return 0

    if maximizing:
        best_score = float("-inf")
    else:
        best_score = float("inf")

    for row, col in valid_moves:
        game.play(row, col)

        try:
            score = minimax(
                game,
                depth - 1,
                ai_player,
                stats,
                radius,
                max_candidates,
                heuristic,
            )
        finally:
            game.undo()

        if maximizing:
            best_score = max(best_score, score)
        else:
            best_score = min(best_score, score)

    return best_score


def find_best_move(
    game,
    ai_player,
    depth=2,
    stats=None,
    radius=None,
    max_candidates=None,
    heuristic=evaluate_board,
):
    """Find the best move for the AI using Minimax."""
    if not isinstance(game, GameState):
        raise TypeError("game must be a GameState instance")

    if game.current_player != ai_player:
        raise ValueError("It is not the AI player's turn")

    if stats is None:
        stats = {"nodes": 0}

    if radius is None:
        radius = candidate_radius(game.n)

    best_score = float("-inf")
    best_move = None

    valid_moves = _get_moves(game, radius, max_candidates)

    for row, col in valid_moves:
        game.play(row, col)

        try:
            score = minimax(
                game,
                depth - 1,
                ai_player,
                stats,
                radius,
                max_candidates,
                heuristic,
            )
        finally:
            game.undo()

        if score > best_score:
            best_score = score
            best_move = (row, col)

    return best_move
