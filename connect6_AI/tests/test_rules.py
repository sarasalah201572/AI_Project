
import pytest

from game.rules import check_win, find_winning_line
from game.constants import BLACK, WHITE


def empty_board():
    return [[0] * 10 for _ in range(10)]


def test_horizontal_win():
    board = empty_board()
    board[5][0:6] = [BLACK] * 6

    assert check_win(board, 5, 5, BLACK)


def test_vertical_win():
    board = empty_board()

    for row in range(6):
        board[row][4] = BLACK

    assert check_win(board, 5, 4, BLACK)


def test_diagonal_win():
    board = empty_board()

    for i in range(6):
        board[i][i] = BLACK

    assert check_win(board, 5, 5, BLACK)


def test_anti_diagonal_win():
    board = empty_board()

    for i in range(6):
        board[i][9 - i] = WHITE

    assert check_win(board, 5, 4, WHITE)


def test_fewer_than_six_stones_is_not_a_win():
    board = empty_board()
    board[5][0:5] = [BLACK] * 5

    assert not check_win(board, 5, 4, BLACK)


def test_broken_line_is_not_a_win():
    board = empty_board()
    board[5][0:7] = [BLACK, BLACK, 0, BLACK, BLACK, BLACK, BLACK]

    assert not check_win(board, 5, 6, BLACK)


def test_opponent_stones_break_the_line():
    board = empty_board()
    board[5][0:7] = [BLACK, BLACK, WHITE, BLACK, BLACK, BLACK, BLACK]

    assert not check_win(board, 5, 6, BLACK)


def test_winning_line_returns_all_coordinates():
    board = empty_board()
    board[5][1:8] = [BLACK] * 7

    line = find_winning_line(board, 5, 4, BLACK)

    assert line is not None
    assert len(line) == 7
    assert all(board[r][c] == BLACK for r, c in line)


def test_winning_line_returns_none_without_win():
    board = empty_board()
    board[5][0:5] = [BLACK] * 5

    assert find_winning_line(board, 5, 4, BLACK) is None


def test_invalid_player_returns_false():
    board = empty_board()

    assert not check_win(board, 5, 5, 3)


def test_wrong_player_returns_false():
    board = empty_board()
    board[5][0:6] = [BLACK] * 6

    assert not check_win(board, 5, 5, WHITE)


def test_invalid_coordinates_return_false():
    board = empty_board()

    assert not check_win(board, -1, 0, BLACK)
    assert not check_win(board, 10, 0, BLACK)


def test_check_win_accepts_board_object():
    from game.board import Board

    board = Board(10)

    for col in range(6):
        board.place(5, col, BLACK)

    assert check_win(board, 5, 5, BLACK)


def test_custom_target_length():
    board = empty_board()
    board[5][0:4] = [BLACK] * 4

    assert check_win(board, 5, 3, BLACK, target=4)
