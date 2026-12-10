from game.constants import BLACK, WHITE
from game.game_state import GameState
from ai.heuristics import evaluate_board

WIN_SCORE = 1_000_000_000


def candidate_radius(size):
    if size <= 10:
        return 2
    return 1


def count_neighbors(board, row, col):
    size = len(board)
    count = 0

    for r in range(max(0, row - 1), min(size, row + 2)):
        for c in range(max(0, col - 1), min(size, col + 2)):
            if board[r][c] != 0:
                count += 1

    return count


def get_valid_moves(board, radius=1, max_candidates=None):
    if radius < 1:
        raise ValueError("radius must be at least 1")

    if max_candidates is not None and max_candidates < 1:
        raise ValueError("max_candidates must be positive")

    size = len(board)

    occupied = []
    for r in range(size):
        for c in range(size):
            if board[r][c] != 0:
                occupied.append((r, c))

    # empty board: play in the center
    if len(occupied) == 0:
        center = size // 2
        return [(center, center)]

    # empty cells near the stones
    candidates = set()
    for row, col in occupied:
        for dr in range(-radius, radius + 1):
            for dc in range(-radius, radius + 1):
                r = row + dr
                c = col + dc
                if 0 <= r < size and 0 <= c < size and board[r][c] == 0:
                    candidates.add((r, c))

    # if nothing found, use all empty cells
    if len(candidates) == 0:
        for r in range(size):
            for c in range(size):
                if board[r][c] == 0:
                    candidates.add((r, c))

    ordered = list(candidates)
    ordered.sort(key=lambda move: (-count_neighbors(board, move[0], move[1]), move[0], move[1]))

    if max_candidates is not None:
        ordered = ordered[:max_candidates]

    return ordered


def _get_grid(game):
    return game.board.grid


def _get_moves(game, radius, max_candidates):
    from ai.move_generator import ordered_moves

    return ordered_moves(
        _get_grid(game),
        game.current_player,
        radius=radius,
        max_candidates=max_candidates,
    )


def minimax(
    game,
    depth,
    ai_player,
    stats=None,
    radius=None,
    max_candidates=None,
    heuristic=evaluate_board,
):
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