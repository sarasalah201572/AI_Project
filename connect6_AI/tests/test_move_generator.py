
import pytest

from ai.move_generator import ordered_moves


def empty_board(n=10):
    return [[0] * n for _ in range(n)]


def test_ordered_moves_puts_winning_move_first():
    board = empty_board()
    board[5][2:7] = [2] * 5
    board[2][2:7] = [1] * 5

    moves = ordered_moves(board, 2)

    assert moves
    assert moves[0] in [(5, 1), (5, 7)]


def test_ordered_moves_puts_blocking_move_first():
    board = empty_board()
    board[5][2:7] = [1] * 5

    moves = ordered_moves(board, 2)

    assert moves
    assert moves[0] in [(5, 1), (5, 7)]


def test_ordered_moves_returns_only_empty_cells():
    board = empty_board()
    board[5][5] = 1
    board[5][6] = 2

    moves = ordered_moves(board, 1)

    for r, c in moves:
        assert board[r][c] == 0


def test_ordered_moves_returns_unique_moves():
    board = empty_board()
    board[5][5] = 1

    moves = ordered_moves(board, 2)

    assert len(moves) == len(set(moves))


def test_ordered_moves_on_empty_board():
    board = empty_board()

    moves = ordered_moves(board, 1)

    assert moves
    assert all(board[r][c] == 0 for r, c in moves)


def test_ordered_moves_respects_max_candidates():
    board = empty_board()
    board[5][5] = 1

    moves = ordered_moves(board, 2, max_candidates=5)

    assert len(moves) <= 5


def test_ordered_moves_does_not_modify_board():
    board = empty_board()
    board[5][5] = 1
    original = [row[:] for row in board]

    ordered_moves(board, 2)

    assert board == original


def test_ordered_moves_with_invalid_player():
    board = empty_board()

    moves = ordered_moves(board, 3)

    assert isinstance(moves, list)
    assert all(board[r][c] == 0 for r, c in moves)


def test_ordered_moves_with_custom_radius():
    board = empty_board()
    board[5][5] = 1

    moves = ordered_moves(board, 2, radius=1)

    assert moves
    assert all(
        max(abs(r - 5), abs(c - 5)) <= 1
        for r, c in moves
    )
