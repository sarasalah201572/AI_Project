"""Fast pattern-based evaluation for non-terminal Connect-6 positions."""

from game.constants import WIN_LENGTH


MAX_WINDOW_SCORE = 1_000_000
MAX_BOARD_SCORE = 999_999  # below the terminal score of 1_000_000 + depth
OPEN_FOUR_BONUS = 5_000
DOUBLE_THREAT_BONUS = 20_000


def evaluate_window(window, player):
    """Score one ``WIN_LENGTH`` window from ``player``'s point of view."""
    opponent = 3 - player
    count = window.count(player)
    opponent_count = window.count(opponent)

    if count == 0:
        return 0
    if count >= WIN_LENGTH:
        return MAX_WINDOW_SCORE

    scores = {
        stones: 10 ** (stones - 1) for stones in range(1, WIN_LENGTH)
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

    # Broken threes/fours such as X X . X are useful threats.
    if count >= 3:
        for i in range(len(window) - 2):
            if (
                window[i] == player
                and window[i + 1] == 0
                and window[i + 2] == player
            ):
                score += 15

    # An unblocked four with both ends open is a strong forcing threat.
    if (
        longest_run == WIN_LENGTH - 1
        and run_start > 0
        and run_start + longest_run < len(window)
        and window[run_start - 1] == 0
        and window[run_start + longest_run] == 0
    ):
        score += OPEN_FOUR_BONUS

    # Blocked windows still have value, but less than open ones.
    if opponent_count:
        score = score * max(1, WIN_LENGTH - opponent_count) // WIN_LENGTH

    return score


def evaluate_board(board, player):
    """Evaluate a whole board by summing window scores for both players."""
    size = len(board)
    opponent = 3 - player
    directions = [
        (0, 1),
        (1, 0),
        (1, 1),
        (1, -1),
    ]

    total_score = 0
    player_threats = 0
    opponent_threats = 0

    for row in range(size):
        for col in range(size):
            for dr, dc in directions:
                span = WIN_LENGTH - 1
                end_row = row + span * dr
                end_col = col + span * dc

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

    # Keep heuristic scores strictly below terminal win scores.
    return max(-MAX_BOARD_SCORE, min(MAX_BOARD_SCORE, total_score))
