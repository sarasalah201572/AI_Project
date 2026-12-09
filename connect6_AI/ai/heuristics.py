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


# ======================================================================
# Heuristic 1 -- simple open-window stone counting
# ======================================================================
#: Terminal score used by both new heuristics.  It is deliberately far
#: above any non-terminal board score so search never trades a win for
#: material.
HEURISTIC_WIN_SCORE = 1_000_000_000
HEURISTIC_MAX_BOARD_SCORE = 999_000_000

#: Increasing value for 1..5 friendly stones in an otherwise empty window.
HEURISTIC_1_WEIGHTS = {1: 1, 2: 10, 3: 100, 4: 10_000, 5: 100_000}


def _as_grid(board):
    """Return a raw nested-list grid for a Board or a plain grid."""
    return board.grid if hasattr(board, "grid") else board


def heuristic_1(board, player):
    """Basic evaluation: count clean length-6 windows for each side.

    A window is *clean* when it contains no opponent stone.  Clean windows
    are worth ``HEURISTIC_1_WEIGHTS[stones]``; the opponent's clean windows
    are subtracted.  Windows containing both colours are ignored.  This is
    the classic fast Connect-6 material heuristic and intentionally has no
    notion of open ends or immediate threats.
    """
    grid = _as_grid(board)
    n = len(grid)
    if n < WIN_LENGTH:
        return 0

    opponent = 3 - player
    directions = ((0, 1), (1, 0), (1, 1), (1, -1))
    total = 0
    player_won = False
    opponent_won = False

    for row in range(n):
        for col in range(n):
            for dr, dc in directions:
                end_row = row + (WIN_LENGTH - 1) * dr
                end_col = col + (WIN_LENGTH - 1) * dc
                if not (0 <= end_row < n and 0 <= end_col < n):
                    continue

                player_stones = 0
                opponent_stones = 0
                for step in range(WIN_LENGTH):
                    cell = grid[row + step * dr][col + step * dc]
                    if cell == player:
                        player_stones += 1
                    elif cell == opponent:
                        opponent_stones += 1

                if player_stones == WIN_LENGTH:
                    player_won = True
                elif opponent_stones == WIN_LENGTH:
                    opponent_won = True
                elif opponent_stones == 0 and player_stones:
                    total += HEURISTIC_1_WEIGHTS[player_stones]
                elif player_stones == 0 and opponent_stones:
                    total -= HEURISTIC_1_WEIGHTS[opponent_stones]

    if player_won and opponent_won:
        return 0
    if player_won:
        return HEURISTIC_WIN_SCORE
    if opponent_won:
        return -HEURISTIC_WIN_SCORE
    return max(-HEURISTIC_MAX_BOARD_SCORE, min(HEURISTIC_MAX_BOARD_SCORE, total))


# ======================================================================
# Heuristic 2 -- advanced, threat-aware evaluation
# ======================================================================
#: Base values are larger than Heuristic 1 because clean fours and fives are
#: forcing in Connect-6 (two stones can complete a four, one stone a five).
HEURISTIC_2_WEIGHTS = {1: 2, 2: 20, 3: 250, 4: 6_000, 5: 90_000}
FOUR_THREAT_BONUS = 45_000
FIVE_THREAT_BONUS = 250_000
DOUBLE_THREAT_BONUS = 80_000
CENTRAL_BONUS = 3
#: Opponent forcing threats are slightly more valuable to stop than one's
#: own threats are to create, producing a defensive bias.
OPPONENT_THREAT_FACTOR = 3


def heuristic_2(board, player):
    """Advanced evaluation with open ends, threats and centre control.

    Compared with :func:`heuristic_1` this adds:

    * an open/half-open/closed multiplier based on the cells immediately
      outside each six-cell window;
    * explicit bonuses for fours and fives (a clean four can be completed
      with one two-stone turn, a clean five with a single stone);
    * extra penalties for the opponent's fours and fives (defensive bias);
    * a bonus for multiple simultaneous forcing windows (double threats);
    * a small central-position bonus.

    The result is still bounded well below :data:`HEURISTIC_WIN_SCORE`.
    """
    grid = _as_grid(board)
    n = len(grid)
    if n < WIN_LENGTH:
        return 0

    opponent = 3 - player
    directions = ((0, 1), (1, 0), (1, 1), (1, -1))
    total = 0
    player_won = False
    opponent_won = False
    player_forcing = 0
    opponent_forcing = 0

    for row in range(n):
        for col in range(n):
            for dr, dc in directions:
                end_row = row + (WIN_LENGTH - 1) * dr
                end_col = col + (WIN_LENGTH - 1) * dc
                if not (0 <= end_row < n and 0 <= end_col < n):
                    continue

                player_stones = 0
                opponent_stones = 0
                for step in range(WIN_LENGTH):
                    cell = grid[row + step * dr][col + step * dc]
                    if cell == player:
                        player_stones += 1
                    elif cell == opponent:
                        opponent_stones += 1

                if player_stones == WIN_LENGTH:
                    player_won = True
                    continue
                if opponent_stones == WIN_LENGTH:
                    opponent_won = True
                    continue
                if player_stones and opponent_stones:
                    # A blocked/mixed window is not a usable line.
                    continue

                if player_stones:
                    value = HEURISTIC_2_WEIGHTS[player_stones]
                    value = _openness_factor(
                        grid, n, row, col, dr, dc, player, opponent, value
                    )
                    if player_stones == 4:
                        value += FOUR_THREAT_BONUS
                        player_forcing += 1
                    elif player_stones == 5:
                        value += FIVE_THREAT_BONUS
                        player_forcing += 1
                    total += value
                elif opponent_stones:
                    value = HEURISTIC_2_WEIGHTS[opponent_stones]
                    value = _openness_factor(
                        grid, n, row, col, dr, dc, opponent, player, value
                    )
                    if opponent_stones == 4:
                        value += FOUR_THREAT_BONUS
                        opponent_forcing += 1
                    elif opponent_stones == 5:
                        value += FIVE_THREAT_BONUS
                        opponent_forcing += 1
                    # Defensive bias: blocking the opponent's forcing lines
                    # matters more than building a symmetric one.
                    if opponent_stones >= 4:
                        value *= OPPONENT_THREAT_FACTOR
                    total -= value

    if player_won and opponent_won:
        return 0
    if player_won:
        return HEURISTIC_WIN_SCORE
    if opponent_won:
        return -HEURISTIC_WIN_SCORE

    if player_forcing >= 2:
        total += DOUBLE_THREAT_BONUS * (player_forcing - 1)
    if opponent_forcing >= 2:
        total -= DOUBLE_THREAT_BONUS * (opponent_forcing - 1)

    total += _central_balance(grid, n, player, opponent)
    return max(-HEURISTIC_MAX_BOARD_SCORE, min(HEURISTIC_MAX_BOARD_SCORE, total))


def _openness_factor(grid, n, row, col, dr, dc, own, opponent, value):
    """Scale ``value`` by how open the window's two outer ends are.

    The cells inspected are immediately before the window and immediately
    after it, along the same axis.  Empty exterior cells make the line more
    dangerous; opponent stones or the board edge make it less so.
    """
    open_ends = 0
    own_ends = 0

    for sign in (-1, 1):
        if sign == -1:
            rr, cc = row - dr, col - dc
        else:
            rr, cc = row + WIN_LENGTH * dr, col + WIN_LENGTH * dc

        if not (0 <= rr < n and 0 <= cc < n):
            continue
        cell = grid[rr][cc]
        if cell == 0:
            open_ends += 1
        elif cell == own:
            own_ends += 1

    if open_ends == 2:
        return value * 3 // 2  # fully open
    if open_ends == 1 or own_ends:
        return value * 5 // 4  # half-open / connected to another line
    return value * 4 // 5  # closed on both ends


def _central_balance(grid, n, player, opponent):
    """Small bonus for owning stones closer to the board centre."""
    centre = n // 2
    balance = 0
    for row in range(n):
        for col in range(n):
            cell = grid[row][col]
            if cell != player and cell != opponent:
                continue
            distance = max(abs(row - centre), abs(col - centre))
            value = max(0, centre - distance) * CENTRAL_BONUS
            if cell == player:
                balance += value
            else:
                balance -= value
    return balance


#: Common interface used by the search algorithms.  Either heuristic can be
#: injected; the algorithms themselves never import one directly.
HEURISTICS = {
    "heuristic_1": heuristic_1,
    "heuristic_2": heuristic_2,
}
