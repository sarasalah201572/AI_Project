from ai.heuristics import (
    WIN_SCORE,
    evaluate_board,
    evaluate_window,
    heuristic_1,
    heuristic_2,
)


# --------------------------------------------------
# Old evaluation helper tests
# --------------------------------------------------

def test_empty_window():
    window = [0, 0, 0, 0, 0, 0]

    assert evaluate_window(window, 1) == 0


def test_opponent_blocks_window():
    window = [1, 1, 2, 1, 0, 0]

    assert evaluate_window(window, 1) == 0


def test_one_stone_gets_score():
    window = [1, 0, 0, 0, 0, 0]

    assert evaluate_window(window, 1) == 1


def test_more_stones_get_higher_score():
    window_three = [1, 1, 1, 0, 0, 0]
    window_four = [1, 1, 1, 1, 0, 0]

    assert evaluate_window(window_four, 1) > evaluate_window(
        window_three, 1
    )


def test_six_stones_get_highest_score():
    window = [1, 1, 1, 1, 1, 1]

    assert evaluate_window(window, 1) == 1000000


def test_consecutive_stones_get_run_bonus():
    consecutive = [1, 1, 1, 1, 0, 0]
    broken = [1, 0, 1, 0, 1, 1]

    assert evaluate_window(consecutive, 1) > evaluate_window(
        broken, 1
    )


def test_broken_pattern_gets_bonus():
    broken = [1, 1, 0, 1, 1, 0]
    without_broken_pattern = [1, 1, 0, 0, 1, 1]

    assert evaluate_window(broken, 1) > evaluate_window(
        without_broken_pattern, 1
    )


def test_player_two_evaluation():
    window = [2, 2, 2, 0, 0, 0]

    assert evaluate_window(window, 2) > 0


# --------------------------------------------------
# Old board evaluation tests
# --------------------------------------------------

def test_empty_board():
    board = [[0] * 10 for _ in range(10)]

    assert evaluate_board(board, 1) == 0


def test_player_advantage():
    board = [[0] * 10 for _ in range(10)]
    board[2][2:5] = [1, 1, 1]

    assert evaluate_board(board, 1) > 0


def test_opponent_advantage():
    board = [[0] * 10 for _ in range(10)]
    board[2][2:5] = [2, 2, 2]

    assert evaluate_board(board, 1) < 0


def test_six_stones_win_score():
    board = [[0] * 10 for _ in range(10)]
    board[2][2:8] = [1, 1, 1, 1, 1, 1]

    assert evaluate_board(board, 1) > 0
    assert evaluate_board(board, 1) > evaluate_board(board, 2)


def test_vertical_evaluation():
    board = [[0] * 10 for _ in range(10)]

    for row in range(2, 5):
        board[row][3] = 1

    assert evaluate_board(board, 1) > 0


def test_diagonal_evaluation():
    board = [[0] * 10 for _ in range(10)]

    for i in range(3):
        board[2 + i][2 + i] = 1

    assert evaluate_board(board, 1) > 0


def test_reverse_diagonal_evaluation():
    board = [[0] * 10 for _ in range(10)]

    for i in range(3):
        board[2 + i][5 - i] = 1

    assert evaluate_board(board, 1) > 0


def test_dangerous_opponent_pattern():
    board = [[0] * 10 for _ in range(10)]
    board[2][2:6] = [2, 2, 2, 2]

    assert evaluate_board(board, 1) < 0


def test_evaluation_symmetry():
    board = [[0] * 10 for _ in range(10)]

    board[2][2:5] = [1, 1, 1]
    board[4][3:6] = [2, 2, 2]

    assert evaluate_board(board, 1) == -evaluate_board(board, 2)


def test_broken_pattern_on_board():
    board = [[0] * 10 for _ in range(10)]
    board[2][1:6] = [1, 1, 0, 1, 1]

    assert evaluate_board(board, 1) > 0


# --------------------------------------------------
# Heuristic 1 tests
# --------------------------------------------------

def test_h1_empty_board():
    board = [[0] * 10 for _ in range(10)]

    assert heuristic_1(board, 1) == 0


def test_h1_rewards_own_stones():
    board = [[0] * 10 for _ in range(10)]
    board[4][2:5] = [1, 1, 1]

    assert heuristic_1(board, 1) > 0


def test_h1_penalizes_opponent_stones():
    board = [[0] * 10 for _ in range(10)]
    board[4][2:5] = [2, 2, 2]

    assert heuristic_1(board, 1) < 0


def test_h1_rewards_more_connected_stones():
    board_three = [[0] * 10 for _ in range(10)]
    board_four = [[0] * 10 for _ in range(10)]

    board_three[4][2:5] = [1, 1, 1]
    board_four[4][2:6] = [1, 1, 1, 1]

    assert heuristic_1(board_four, 1) > heuristic_1(
        board_three, 1
    )


def test_h1_detects_horizontal_win():
    board = [[0] * 10 for _ in range(10)]
    board[4][2:8] = [1, 1, 1, 1, 1, 1]

    assert heuristic_1(board, 1) == WIN_SCORE


def test_h1_detects_opponent_win():
    board = [[0] * 10 for _ in range(10)]
    board[4][2:8] = [2, 2, 2, 2, 2, 2]

    assert heuristic_1(board, 1) == -WIN_SCORE


def test_h1_evaluation_symmetry():
    board = [[0] * 10 for _ in range(10)]

    board[2][2:5] = [1, 1, 1]
    board[5][3:6] = [2, 2, 2]

    assert heuristic_1(board, 1) == -heuristic_1(board, 2)


# --------------------------------------------------
# Heuristic 2 tests
# --------------------------------------------------

def test_h2_empty_board():
    board = [[0] * 10 for _ in range(10)]

    assert heuristic_2(board, 1) == 0


def test_h2_rewards_own_stones():
    board = [[0] * 10 for _ in range(10)]
    board[4][2:5] = [1, 1, 1]

    assert heuristic_2(board, 1) > 0


def test_h2_penalizes_opponent_stones():
    board = [[0] * 10 for _ in range(10)]
    board[4][2:5] = [2, 2, 2]

    assert heuristic_2(board, 1) < 0


def test_h2_rewards_four_stone_threat():
    board_three = [[0] * 10 for _ in range(10)]
    board_four = [[0] * 10 for _ in range(10)]

    board_three[4][2:5] = [1, 1, 1]
    board_four[4][2:6] = [1, 1, 1, 1]

    assert heuristic_2(board_four, 1) > heuristic_2(
        board_three, 1
    )


def test_h2_gives_priority_to_opponent_threat():
    own_board = [[0] * 10 for _ in range(10)]
    opponent_board = [[0] * 10 for _ in range(10)]

    own_board[4][2:6] = [1, 1, 1, 1]
    opponent_board[4][2:6] = [2, 2, 2, 2]

    own_score = heuristic_2(own_board, 1)
    opponent_score = heuristic_2(opponent_board, 1)

    assert own_score > 0
    assert opponent_score < 0


def test_h2_detects_horizontal_win():
    board = [[0] * 10 for _ in range(10)]
    board[4][2:8] = [1, 1, 1, 1, 1, 1]

    assert heuristic_2(board, 1) == WIN_SCORE


def test_h2_detects_opponent_win():
    board = [[0] * 10 for _ in range(10)]
    board[4][2:8] = [2, 2, 2, 2, 2, 2]

    assert heuristic_2(board, 1) == -WIN_SCORE


def test_h2_uses_asymmetric_opponent_threat_weight():
    board = [[0] * 10 for _ in range(10)]

    board[2][2:5] = [1, 1, 1]
    board[5][3:6] = [2, 2, 2]

    score_player_1 = heuristic_2(board, 1)
    score_player_2 = heuristic_2(board, 2)

    # H2 intentionally gives more weight to opponent threats.
    assert score_player_1 != -score_player_2


def test_h1_and_h2_are_independent():
    board = [[0] * 10 for _ in range(10)]
    board[4][2:6] = [1, 1, 1, 1]

    h1_score = heuristic_1(board, 1)
    h2_score = heuristic_2(board, 1)

    assert h1_score > 0
    assert h2_score > 0
    assert h1_score != h2_score
