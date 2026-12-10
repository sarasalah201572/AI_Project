from game.board import check_winner
from game.constants import DIRECTIONS, WIN_LENGTH
from ai.heuristics import evaluate_window
from ai.minimax import candidate_radius, get_valid_moves

WIN_SCORE = 100_000_000
BLOCK_SCORE = 10_000_000

def _proximity(board, row, col):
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
    opponent = 3 - player
    size = len(board)

    # put the stone temporarily
    board[row][col] = player
    score = 0

    for dr, dc in DIRECTIONS:
        for offset in range(WIN_LENGTH):
            start_r = row - offset * dr
            start_c = col - offset * dc

            window = []
            inside = True

            for i in range(WIN_LENGTH):
                r = start_r + i * dr
                c = start_c + i * dc

                if r < 0 or r >= size or c < 0 or c >= size:
                    inside = False
                    break

                window.append(board[r][c])

            if inside:
                score += evaluate_window(window, player)
                score -= evaluate_window(window, opponent)

    board[row][col] = 0
    return score

def ordered_moves(board, player, radius=None, max_candidates=None):
    if radius is None:
        radius = candidate_radius(len(board))

    opponent = 3 - player
    scored = []

    # get all moves first, the limit is applied at the end
    moves = get_valid_moves(board, radius=radius, max_candidates=None)

    for row, col in moves:
        # does this move win?
        board[row][col] = player
        wins = check_winner(board, row, col, player)
        board[row][col] = 0

        if wins:
            scored.append((WIN_SCORE, row, col))
            continue

        # does this move block an opponent win?
        board[row][col] = opponent
        blocks = check_winner(board, row, col, opponent)
        board[row][col] = 0

        if blocks:
            scored.append((BLOCK_SCORE, row, col))
            continue

        # normal move
        score = _local_score(board, row, col, player)
        score += 5 * _proximity(board, row, col)
        scored.append((score, row, col))

    scored.sort(key=lambda item: (-item[0], item[1], item[2]))

    if max_candidates is not None:
        tactical_moves = []
        normal_moves = []

        for item in scored:
            if item[0] >= BLOCK_SCORE:
                tactical_moves.append(item)
            else:
                normal_moves.append(item)

        remaining_slots = max(0, max_candidates - len(tactical_moves))

        # keep all winning/blocking moves even if more than max_candidates
        selected = tactical_moves + normal_moves[:remaining_slots]
        selected.sort(key=lambda item: (-item[0], item[1], item[2]))
        scored = selected

    result = []
    for score, row, col in scored:
        result.append((row, col))

    return result