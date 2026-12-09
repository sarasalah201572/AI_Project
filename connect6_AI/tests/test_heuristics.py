"""Tests for Heuristic 1 and Heuristic 2 (Person 2).

The two heuristics are independent implementations: neither calls the other
and neither keeps hidden state between calls.
"""

from ai.heuristics import (
    HEURISTIC_WIN_SCORE,
    heuristic_1,
    heuristic_2,
)


def empty_board(n=10):
    return [[0] * n for _ in range(n)]


def open_four_board():
    board = empty_board()
    board[5][2:6] = [1, 1, 1, 1]
    return board


def blocked_four_board():
    board = open_four_board()
    board[5][1] = 2
    board[5][6] = 2
    return board


def six_in_a_row_board():
    board = empty_board()
    board[5][2:8] = [1] * 6
    return board


def test_empty_board_scores_zero():
    board = empty_board()
    assert heuristic_1(board, 1) == 0
    assert heuristic_2(board, 1) == 0


def test_one_sided_advantage_is_positive_for_both():
    board = empty_board()
    board[2][2:5] = [1, 1, 1]

    assert heuristic_1(board, 1) > 0
    assert heuristic_2(board, 1) > 0


def test_opponent_advantage_is_negative_for_both():
    board = empty_board()
    board[2][2:5] = [2, 2, 2]

    assert heuristic_1(board, 1) < 0
    assert heuristic_2(board, 1) < 0


def test_blocked_line_is_worth_less_than_open_line():
    open_board = open_four_board()
    blocked_board = blocked_four_board()

    assert heuristic_1(blocked_board, 1) < heuristic_1(open_board, 1)
    assert heuristic_2(blocked_board, 1) < heuristic_2(open_board, 1)


def test_open_four_is_a_strong_threat_in_heuristic_2():
    board = open_four_board()

    # In Connect-6 a clean four can be completed with one two-stone turn.
    assert heuristic_2(board, 1) > heuristic_1(board, 1)
    assert heuristic_2(board, 1) > 100_000


def test_heuristic_2_rewards_double_threats():
    single = open_four_board()

    double = open_four_board()
    double[2][2:6] = [1, 1, 1, 1]

    assert heuristic_2(double, 1) > heuristic_2(single, 1)


def test_terminal_win_and_loss_scores():
    board = six_in_a_row_board()

    assert heuristic_1(board, 1) == HEURISTIC_WIN_SCORE
    assert heuristic_2(board, 1) == HEURISTIC_WIN_SCORE
    assert heuristic_1(board, 2) == -HEURISTIC_WIN_SCORE
    assert heuristic_2(board, 2) == -HEURISTIC_WIN_SCORE


def test_more_than_six_in_a_row_still_wins():
    board = empty_board()
    board[3][1:8] = [1] * 7

    assert heuristic_1(board, 1) == HEURISTIC_WIN_SCORE
    assert heuristic_2(board, 1) == HEURISTIC_WIN_SCORE


def test_heuristic_1_is_symmetric_for_non_terminal_positions():
    board = empty_board()
    board[2][2:5] = [1, 1, 1]
    board[5][4:7] = [2, 2, 2]

    assert heuristic_1(board, 1) == -heuristic_1(board, 2)


def test_heuristic_2_keeps_defensive_bias_for_opponent_threats():
    # From player 1's point of view an opponent four is slightly more
    # alarming than an own four is valuable.
    board = empty_board()
    board[2][2:6] = [1, 1, 1, 1]
    board[6][2:6] = [2, 2, 2, 2]

    assert heuristic_2(board, 1) < 0


def test_print_both_heuristic_scores_for_handmade_positions():
    """Print a side-by-side comparison (useful when running pytest -s)."""
    positions = {
        "empty": empty_board(),
        "three": None,
        "open four": open_four_board(),
        "blocked four": blocked_four_board(),
        "six in a row": six_in_a_row_board(),
    }
    positions["three"] = empty_board()
    positions["three"][2][2:5] = [1, 1, 1]

    for name, board in positions.items():
        score_1 = heuristic_1(board, 1)
        score_2 = heuristic_2(board, 1)
        print(f"{name:15s} heuristic_1={score_1:>12} heuristic_2={score_2:>12}")
        assert isinstance(score_1, int)
        assert isinstance(score_2, int)
