
"""Heuristic evaluation functions for Connect-6."""

from game.constants import WIN_LENGTH


# --------------------------------------------------
# Shared constants
# --------------------------------------------------

WIN_SCORE = 1_000_000_000
MAX_HEURISTIC_SCORE = 999_000_000

DIRECTIONS = [
    (0, 1),
    (1, 0),
    (1, 1),
    (1, -1),
]


# --------------------------------------------------
# Old evaluation helpers
# Kept for move_generator compatibility
# --------------------------------------------------

MAX_WINDOW_SCORE = 1_000_000
MAX_BOARD_SCORE = 999_999
OPEN_FOUR_BONUS = 5_000
DOUBLE_THREAT_BONUS = 20_000


def evaluate_window(window, player):
    """Score one WIN_LENGTH window from player's point of view."""

    opponent = 3 - player
    count = window.count(player)
    opponent_count = window.count(opponent)

    if count == 0 or opponent_count > 0:
        return 0

    if count >= WIN_LENGTH:
        return MAX_WINDOW_SCORE

    scores = {
        stones: 10 ** (stones - 1)
        for stones in range(1, WIN_LENGTH)
    }

    score = scores[count]

    longest_run = 0
    current_run = 0
    run_start = 0

    for index, cell in enumerate(window):
        if cell == player:
            if current_run == 0:
                run_start = index

            current_run += 1
            longest_run = max(longest_run, current_run)
        else:
            current_run = 0

    run_bonus = {
        stones: 2 * 10 ** (stones - 1)
        for stones in range(2, WIN_LENGTH)
    }

    score += run_bonus.get(longest_run, 0)

    # Broken patterns such as X X . X.
    if count >= 3:
        for i in range(len(window) - 2):
            if (
                window[i] == player
                and window[i + 1] == 0
                and window[i + 2] == player
            ):
                score += 15

    # Open four.
    if (
        longest_run == WIN_LENGTH - 1
        and run_start > 0
        and run_start + longest_run < len(window)
        and window[run_start - 1] == 0
        and window[run_start + longest_run] == 0
    ):
        score += OPEN_FOUR_BONUS

    return score


def evaluate_board(board, player):
    """Original evaluation function kept for compatibility."""

    size = len(board)
    opponent = 3 - player

    total_score = 0
    player_threats = 0
    opponent_threats = 0

    for row in range(size):
        for col in range(size):
            for dr, dc in DIRECTIONS:
                end_row = row + (WIN_LENGTH - 1) * dr
                end_col = col + (WIN_LENGTH - 1) * dc

                if not (0 <= end_row < size and 0 <= end_col < size):
                    continue

                window = [
                    board[row + i * dr][col + i * dc]
                    for i in range(WIN_LENGTH)
                ]

                total_score += evaluate_window(window, player)
                total_score -= evaluate_window(window, opponent)

                if (
                    opponent not in window
                    and window.count(player) >= WIN_LENGTH - 1
                ):
                    player_threats += 1

                if (
                    player not in window
                    and window.count(opponent) >= WIN_LENGTH - 1
                ):
                    opponent_threats += 1

    if player_threats >= 2:
        total_score += DOUBLE_THREAT_BONUS * (player_threats - 1)

    if opponent_threats >= 2:
        total_score -= DOUBLE_THREAT_BONUS * (opponent_threats - 1)

    return max(-MAX_BOARD_SCORE, min(MAX_BOARD_SCORE, total_score))


# --------------------------------------------------
# Shared helper functions for H1 and H2
# --------------------------------------------------

def _as_grid(board):
    """Accept a GameState, Board, or raw grid."""

    if hasattr(board, "board"):
        board = board.board

    if hasattr(board, "grid"):
        board = board.grid

    return board


def _get_windows(board):
    """Generate all valid six-cell windows on the board."""

    board = _as_grid(board)
    size = len(board)

    for row in range(size):
        for col in range(size):
            for dr, dc in DIRECTIONS:

                end_row = row + (WIN_LENGTH - 1) * dr
                end_col = col + (WIN_LENGTH - 1) * dc

                if not (
                    0 <= end_row < size
                    and 0 <= end_col < size
                ):
                    continue

                window = [
                    board[row + i * dr][col + i * dc]
                    for i in range(WIN_LENGTH)
                ]

                yield window, row, col, dr, dc


def _terminal_score(board, player):
    """Return a terminal score if either player has won."""

    board = _as_grid(board)
    opponent = 3 - player

    player_won = False
    opponent_won = False

    for window, _, _, _, _ in _get_windows(board):
        if all(cell == player for cell in window):
            player_won = True

        if all(cell == opponent for cell in window):
            opponent_won = True

    if player_won and opponent_won:
        return 0

    if player_won:
        return WIN_SCORE

    if opponent_won:
        return -WIN_SCORE

    return None


# --------------------------------------------------
# Heuristic 1: Basic pattern evaluation
# --------------------------------------------------

H1_WEIGHTS = {
    1: 1,
    2: 10,
    3: 100,
    4: 10_000,
    5: 100_000,
}


def heuristic_1(board, player):
    """Evaluate the board using the number of stones in each window."""

    board = _as_grid(board)
    opponent = 3 - player

    terminal = _terminal_score(board, player)

    if terminal is not None:
        return terminal

    total_score = 0

    for window, _, _, _, _ in _get_windows(board):

        own_count = window.count(player)
        opponent_count = window.count(opponent)

        # Ignore windows containing both players.
        if own_count and opponent_count:
            continue

        if own_count:
            total_score += H1_WEIGHTS[own_count]

        elif opponent_count:
            total_score -= H1_WEIGHTS[opponent_count]

    return max(
        -MAX_HEURISTIC_SCORE,
        min(MAX_HEURISTIC_SCORE, total_score),
    )


# --------------------------------------------------
# Heuristic 2: Advanced threat-based evaluation
# --------------------------------------------------

H2_WEIGHTS = {
    1: 2,
    2: 20,
    3: 250,
    4: 6_000,
    5: 90_000,
}

OPEN_END_BONUS = 1.5
FOUR_THREAT_BONUS = 45_000
FIVE_THREAT_BONUS = 250_000
DOUBLE_THREAT_BONUS_H2 = 80_000
OPPONENT_THREAT_FACTOR = 3
CENTRAL_BONUS = 3


def _count_open_ends(board, row, col, dr, dc):
    """Count empty cells immediately before and after a window."""

    size = len(board)
    open_ends = 0

    before_row = row - dr
    before_col = col - dc

    after_row = row + WIN_LENGTH * dr
    after_col = col + WIN_LENGTH * dc

    if (
        0 <= before_row < size
        and 0 <= before_col < size
        and board[before_row][before_col] == 0
    ):
        open_ends += 1

    if (
        0 <= after_row < size
        and 0 <= after_col < size
        and board[after_row][after_col] == 0
    ):
        open_ends += 1

    return open_ends


def _central_balance(board, player):
    """Give a small bonus to stones closer to the board center."""

    size = len(board)
    center = (size - 1) / 2
    score = 0

    for row in range(size):
        for col in range(size):
            distance = abs(row - center) + abs(col - center)
            bonus = max(0, size - distance)

            if board[row][col] == player:
                score += bonus

            elif board[row][col] == 3 - player:
                score -= bonus

    return score * CENTRAL_BONUS


def heuristic_2(board, player):
    """Evaluate the board using openness, threats, and central control."""

    board = _as_grid(board)
    opponent = 3 - player

    terminal = _terminal_score(board, player)

    if terminal is not None:
        return terminal

    total_score = 0
    player_threats = 0
    opponent_threats = 0

    for window, row, col, dr, dc in _get_windows(board):

        own_count = window.count(player)
        opponent_count = window.count(opponent)

        # A window containing both players cannot form a winning line.
        if own_count and opponent_count:
            continue

        if own_count == 0 and opponent_count == 0:
            continue

        open_ends = _count_open_ends(
            board, row, col, dr, dc
        )

        if own_count:
            score = H2_WEIGHTS[own_count]

            # Reward windows with open ends.
            if open_ends:
                score *= 1 + (OPEN_END_BONUS * open_ends)

            if own_count == 4:
                score += FOUR_THREAT_BONUS

            elif own_count == 5:
                score += FIVE_THREAT_BONUS

            if own_count >= 4:
                player_threats += 1

            total_score += int(score)

        else:
            score = H2_WEIGHTS[opponent_count]

            if open_ends:
                score *= 1 + (OPEN_END_BONUS * open_ends)

            if opponent_count == 4:
                score += FOUR_THREAT_BONUS

            elif opponent_count == 5:
                score += FIVE_THREAT_BONUS

            if opponent_count >= 4:
                opponent_threats += 1

            # Opponent threats receive extra defensive importance.
            total_score -= int(score * OPPONENT_THREAT_FACTOR)

    if player_threats >= 2:
        total_score += (
            DOUBLE_THREAT_BONUS_H2 * (player_threats - 1)
        )

    if opponent_threats >= 2:
        total_score -= (
            DOUBLE_THREAT_BONUS_H2
            * OPPONENT_THREAT_FACTOR
            * (opponent_threats - 1)
        )

    total_score += _central_balance(board, player)

    return max(
        -MAX_HEURISTIC_SCORE,
        min(MAX_HEURISTIC_SCORE, total_score),
    )


# --------------------------------------------------
# Heuristic registry
# --------------------------------------------------

HEURISTICS = {
    "heuristic_1": heuristic_1,
    "heuristic_2": heuristic_2,
}
