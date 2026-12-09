
"""Fast candidate-move ordering for Connect-6 search."""

from game.board import check_winner
from game.constants import DIRECTIONS, WIN_LENGTH
from ai.heuristics import evaluate_window
from ai.minimax import candidate_radius, get_valid_moves


WIN_SCORE = 100_000_000
BLOCK_SCORE = 10_000_000


def _proximity(board, row, col):
    """Count occupied immediate neighbours of a cell."""
    size = len(board)
    count = 0

    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue

            r = row + dr
            c = col + dc

            if 0 <= r < size and 0 <= c < size:
                if board[r][c] != 0:
                    count += 1

    return count


def _local_score(board, row, col, player):
    """Score every WIN_LENGTH window containing the candidate cell."""
    opponent = 3 - player
    size = len(board)

    board[row][col] = player
    score = 0

    try:
        for dr, dc in DIRECTIONS:
            for offset in range(WIN_LENGTH):
                start_r = row - offset * dr
                start_c = col - offset * dc

                window = []

                for i in range(WIN_LENGTH):
                    r = start_r + i * dr
                    c = start_c + i * dc

                    if not (0 <= r < size and 0 <= c < size):
                        break

                    window.append(board[r][c])

                else:
                    score += evaluate_window(window, player)
                    score -= evaluate_window(window, opponent)

    finally:
        board[row][col] = 0

    return score


def ordered_moves(board, player, radius=None, max_candidates=None):
    """Prioritize winning and blocking moves before applying the candidate cap."""

    if radius is None:
        radius = candidate_radius(len(board))

    opponent = 3 - player
    scored = []

    # Important: generate ALL legal candidate moves first.
    # Do not apply max_candidates before checking tactical moves.
    moves = get_valid_moves(
        board,
        radius=radius,
        max_candidates=None,
    )

    for row, col in moves:

        # Check whether this move wins immediately.
        board[row][col] = player

        try:
            wins = check_winner(board, row, col, player)
        finally:
            board[row][col] = 0

        if wins:
            scored.append((WIN_SCORE, row, col))
            continue

        # Check whether this cell blocks an immediate opponent win.
        board[row][col] = opponent

        try:
            blocks = check_winner(board, row, col, opponent)
        finally:
            board[row][col] = 0

        if blocks:
            scored.append((BLOCK_SCORE, row, col))
            continue

        # Evaluate ordinary moves.
        score = _local_score(board, row, col, player)
        score += 5 * _proximity(board, row, col)

        scored.append((score, row, col))

    # Sort all moves by tactical and positional score.
    scored.sort(key=lambda item: (-item[0], item[1], item[2]))

    # Apply candidate limit only AFTER tactical evaluation.
    if max_candidates is not None:
        tactical_moves = [
            item for item in scored
            if item[0] >= BLOCK_SCORE
        ]

        normal_moves = [
            item for item in scored
            if item[0] < BLOCK_SCORE
        ]

        remaining_slots = max(
            0,
            max_candidates - len(tactical_moves),
        )

        selected = tactical_moves + normal_moves[:remaining_slots]

        # Keep every winning/blocking move, even if their number
        # exceeds max_candidates.
        selected.sort(key=lambda item: (-item[0], item[1], item[2]))
        scored = selected

    return [(row, col) for _, row, col in scored]
