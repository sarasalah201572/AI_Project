from game.constants import WIN_LENGTH

WIN_SCORE = 1_000_000_000
MAX_HEURISTIC_SCORE = 999_000_000

DIRECTIONS = [(0, 1), (1, 0), (1, 1), (1, -1)]

MAX_WINDOW_SCORE = 1_000_000
MAX_BOARD_SCORE = 999_999
OPEN_FOUR_BONUS = 5_000
DOUBLE_THREAT_BONUS = 20_000


def _as_grid(board):
    if hasattr(board, "board"):
        board = board.board
    if hasattr(board, "grid"):
        board = board.grid
    return board


def _get_windows(board):
    # returns a list of (window, row, col, dr, dc)
    board = _as_grid(board)
    size = len(board)
    windows = []

    for row in range(size):
        for col in range(size):
            for dr, dc in DIRECTIONS:
                end_row = row + (WIN_LENGTH - 1) * dr
                end_col = col + (WIN_LENGTH - 1) * dc

                if end_row < 0 or end_row >= size:
                    continue
                if end_col < 0 or end_col >= size:
                    continue

                window = []
                for i in range(WIN_LENGTH):
                    window.append(board[row + i * dr][col + i * dc])

                windows.append((window, row, col, dr, dc))

    return windows


def evaluate_window(window, player):
    opponent = 3 - player
    count = window.count(player)
    opponent_count = window.count(opponent)

    if count == 0 or opponent_count > 0:
        return 0

    if count >= WIN_LENGTH:
        return MAX_WINDOW_SCORE

    score = 10 ** (count - 1)

    # find the longest run of player stones
    longest_run = 0
    current_run = 0
    run_start = 0

    for index in range(len(window)):
        if window[index] == player:
            if current_run == 0:
                run_start = index
            current_run += 1
            if current_run > longest_run:
                longest_run = current_run
        else:
            current_run = 0

    if longest_run >= 2:
        score += 2 * 10 ** (longest_run - 1)

    # broken pattern like X . X
    if count >= 3:
        for i in range(len(window) - 2):
            if window[i] == player and window[i + 1] == 0 and window[i + 2] == player:
                score += 15

    # open four
    if longest_run == WIN_LENGTH - 1 and run_start > 0 and run_start + longest_run < len(window):
        if window[run_start - 1] == 0 and window[run_start + longest_run] == 0:
            score += OPEN_FOUR_BONUS

    return score


def evaluate_board(board, player):
    opponent = 3 - player

    total_score = 0
    player_threats = 0
    opponent_threats = 0

    for window, row, col, dr, dc in _get_windows(board):
        total_score += evaluate_window(window, player)
        total_score -= evaluate_window(window, opponent)

        if opponent not in window and window.count(player) >= WIN_LENGTH - 1:
            player_threats += 1

        if player not in window and window.count(opponent) >= WIN_LENGTH - 1:
            opponent_threats += 1

    if player_threats >= 2:
        total_score += DOUBLE_THREAT_BONUS * (player_threats - 1)

    if opponent_threats >= 2:
        total_score -= DOUBLE_THREAT_BONUS * (opponent_threats - 1)

    return max(-MAX_BOARD_SCORE, min(MAX_BOARD_SCORE, total_score))


def _terminal_score(board, player):
    opponent = 3 - player

    player_won = False
    opponent_won = False

    for window, row, col, dr, dc in _get_windows(board):
        if window.count(player) == WIN_LENGTH:
            player_won = True
        if window.count(opponent) == WIN_LENGTH:
            opponent_won = True

    if player_won and opponent_won:
        return 0
    if player_won:
        return WIN_SCORE
    if opponent_won:
        return -WIN_SCORE

    return None


# Heuristic 1: count stones in each window

H1_WEIGHTS = {
    1: 1,
    2: 10,
    3: 100,
    4: 10_000,
    5: 100_000,
}


def heuristic_1(board, player):
    board = _as_grid(board)
    opponent = 3 - player

    terminal = _terminal_score(board, player)
    if terminal is not None:
        return terminal

    total_score = 0

    for window, row, col, dr, dc in _get_windows(board):
        own_count = window.count(player)
        opponent_count = window.count(opponent)

        # window with both players can't win
        if own_count and opponent_count:
            continue

        if own_count:
            total_score += H1_WEIGHTS[own_count]
        elif opponent_count:
            total_score -= H1_WEIGHTS[opponent_count]

    return max(-MAX_HEURISTIC_SCORE, min(MAX_HEURISTIC_SCORE, total_score))


# Heuristic 2: open ends, threats and center control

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
    size = len(board)
    open_ends = 0

    before_row = row - dr
    before_col = col - dc
    after_row = row + WIN_LENGTH * dr
    after_col = col + WIN_LENGTH * dc

    if 0 <= before_row < size and 0 <= before_col < size:
        if board[before_row][before_col] == 0:
            open_ends += 1

    if 0 <= after_row < size and 0 <= after_col < size:
        if board[after_row][after_col] == 0:
            open_ends += 1

    return open_ends


def _central_balance(board, player):
    size = len(board)
    center = (size - 1) / 2
    score = 0

    for row in range(size):
        for col in range(size):
            distance = abs(row - center) + abs(col - center)#Manhattan Distance
            bonus = max(0, size - distance)

            if board[row][col] == player:
                score += bonus
            elif board[row][col] == 3 - player:
                score -= bonus

    return score * CENTRAL_BONUS


def heuristic_2(board, player):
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

        if own_count and opponent_count:
            continue

        if own_count == 0 and opponent_count == 0:
            continue

        open_ends = _count_open_ends(board, row, col, dr, dc)

        if own_count:
            score = H2_WEIGHTS[own_count]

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

            # opponent threats count more so the AI defends
            total_score -= int(score * OPPONENT_THREAT_FACTOR)

    if player_threats >= 2:
        total_score += DOUBLE_THREAT_BONUS_H2 * (player_threats - 1)

    if opponent_threats >= 2:
        total_score -= DOUBLE_THREAT_BONUS_H2 * OPPONENT_THREAT_FACTOR * (opponent_threats - 1)

    total_score += _central_balance(board, player)

    return max(-MAX_HEURISTIC_SCORE, min(MAX_HEURISTIC_SCORE, total_score))


HEURISTICS = {
    "heuristic_1": heuristic_1,
    "heuristic_2": heuristic_2,
}

