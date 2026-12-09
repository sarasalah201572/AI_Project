"""Fast candidate-move ordering for Connect-6 search."""

from itertools import combinations

from game.board import check_winner
from game.constants import DIRECTIONS, WIN_LENGTH
from ai.config import PAIR_MAX_CANDIDATES, PAIR_MAX_PAIRS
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


def _pair_priority(index_a, index_b, moves, board):
    """Rank a pair using the ordering of its single stones plus proximity."""
    rank = (len(moves) - index_a) + (len(moves) - index_b)
    row_a, col_a = moves[index_a]
    row_b, col_b = moves[index_b]
    distance = max(abs(row_a - row_b), abs(col_a - col_b))
    if distance == 1:
        rank += 6  # adjacent stones cooperate on lines
    elif distance == 2:
        rank += 2
    return rank


def generate_turn_moves(
    board,
    player,
    radius=None,
    max_candidates=None,
    max_pairs=None,
):
    """Generate legal Connect-6 turn moves as tuples of stone coordinates.

    * On an empty board the opening move is a single stone, returned as
      ``(((row, col),),)``.
    * Every other turn returns pairs ``((r1, c1), (r2, c2))``.  Each pair is
      an unordered selection of two distinct empty cells, so ``(A, B)`` is
      never generated twice as ``(B, A)``.
    * Candidates are restricted to cells near existing stones (``radius``)
      and capped by ``max_candidates`` / ``max_pairs`` so plain Minimax stays
      tractable.
    """
    if max_pairs is not None and (
        isinstance(max_pairs, bool)
        or not isinstance(max_pairs, int)
        or max_pairs < 1
    ):
        raise ValueError("max_pairs must be a positive integer or None")

    size = len(board)
    occupied = sum(1 for row in board for cell in row if cell != 0)
    if occupied == 0:
        centre = size // 2
        return [((centre, centre),)]

    if max_candidates is None:
        max_candidates = PAIR_MAX_CANDIDATES
    max_candidates = max(2, max_candidates)
    if max_pairs is None:
        max_pairs = PAIR_MAX_PAIRS

    # Order *all* nearby cells tactically first, then keep the top
    # ``max_candidates``.  Capping before ordering would be dangerous for
    # pairs: proximity alone can discard a cell that completes a four.
    ordered = ordered_moves(board, player, radius=radius, max_candidates=None)
    singles = ordered[:max_candidates]
    if not singles:
        return []
    if len(singles) == 1:
        # Only one empty square remains; the game will end in a draw.
        return [(singles[0],)]

    candidate_pairs = []
    for index_a, index_b in combinations(range(len(singles)), 2):
        priority = _pair_priority(index_a, index_b, singles, board)
        pair = (singles[index_a], singles[index_b])
        candidate_pairs.append((priority, pair))

    candidate_pairs.sort(key=lambda item: -item[0])
    return [pair for _, pair in candidate_pairs[:max_pairs]]


def apply_turn_move(board, stones, player):
    """Apply one turn move to ``board`` and return the placed stones.

    Stops immediately if the first stone completes a line, because in
    Connect-6 the game ends as soon as a winning stone is placed.
    """
    placed = []
    for row, col in stones:
        board[row][col] = player
        placed.append((row, col))
        if check_winner(board, row, col, player):
            break
    return placed


def undo_turn_move(board, stones):
    """Undo a turn move (in reverse order) and return the cells cleared."""
    cleared = []
    for row, col in reversed(list(stones)):
        board[row][col] = 0
        cleared.append((row, col))
    return cleared
