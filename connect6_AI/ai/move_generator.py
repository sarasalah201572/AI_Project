"""Fast candidate-move ordering for Connect-6 search."""

from game.board import check_winner
from game.constants import DIRECTIONS, WIN_LENGTH
from ai.heuristics import evaluate_window
from ai.minimax import candidate_radius, get_valid_moves


WIN_SCORE = 100_000_000
BLOCK_SCORE = 10_000_000


def _proximity(board, row, col):
    """Count occupied immediate neighbours of ``(row, col)``."""
    size = len(board)
    count = 0
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            r, c = row + dr, col + dc
            if 0 <= r < size and 0 <= c < size and board[r][c] != 0:
                count += 1
    return count


def _local_score(board, row, col, player):
    """Score every ``WIN_LENGTH`` window that contains ``(row, col)``."""
    opponent = 3 - player
    size = len(board)
    board[row][col] = player
    score = 0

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

    board[row][col] = 0
    return score


def ordered_moves(board, player, radius=None, max_candidates=None):
    """Return candidate moves sorted by tactical priority (descending).

    Immediate wins come first, then moves that block an opponent win, then
    a cheap local window score plus proximity to existing stones.
    """
    if radius is None:
        radius = candidate_radius(len(board))

    opponent = 3 - player
    scored = []

    for row, col in get_valid_moves(
        board, radius=radius, max_candidates=max_candidates
    ):
        board[row][col] = player
        wins = check_winner(board, row, col, player)
        board[row][col] = 0

        if wins:
            score = WIN_SCORE
        else:
            board[row][col] = opponent
            blocks = check_winner(board, row, col, opponent)
            board[row][col] = 0
            if blocks:
                score = BLOCK_SCORE
            else:
                score = _local_score(board, row, col, player)
                score += 5 * _proximity(board, row, col)

        scored.append((score, row, col))

    scored.sort(key=lambda item: (-item[0], item[1], item[2]))
    return [(row, col) for _, row, col in scored]
