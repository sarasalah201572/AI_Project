
import pytest

from game.board import Board, create_board, is_valid_move, make_move
from game.constants import BLACK, WHITE, EMPTY, WIN_LENGTH


def test_board_creation():
    board = Board(10)

    assert board.n == 10
    assert len(board.grid) == 10
    assert all(len(row) == 10 for row in board.grid)
    assert board.stone_count == 0


def test_new_board_is_empty():
    board = Board(10)

    assert all(cell == EMPTY for row in board.grid for cell in row)
    assert board.is_full() is False


def test_is_inside():
    board = Board(10)

    assert board.is_inside(0, 0)
    assert board.is_inside(9, 9)
    assert not board.is_inside(-1, 0)
    assert not board.is_inside(0, 10)


def test_is_empty():
    board = Board(10)
    board.place(3, 4, BLACK)

    assert board.is_empty(3, 4) is False
    assert board.is_empty(3, 5) is True
    assert board.is_empty(-1, 0) is False


def test_place_stone():
    board = Board(10)

    board.place(2, 3, BLACK)

    assert board.grid[2][3] == BLACK
    assert board.stone_count == 1


def test_cannot_place_on_occupied_cell():
    board = Board(10)
    board.place(2, 3, BLACK)

    with pytest.raises(ValueError):
        board.place(2, 3, WHITE)


def test_cannot_place_outside_board():
    board = Board(10)

    with pytest.raises(ValueError):
        board.place(10, 0, BLACK)


def test_cannot_place_invalid_player():
    board = Board(10)

    with pytest.raises(ValueError):
        board.place(2, 3, 3)


def test_remove_stone():
    board = Board(10)
    board.place(2, 3, BLACK)

    removed_player = board.remove(2, 3)

    assert removed_player == BLACK
    assert board.grid[2][3] == EMPTY
    assert board.stone_count == 0


def test_cannot_remove_empty_cell():
    board = Board(10)

    with pytest.raises(ValueError):
        board.remove(2, 3)


def test_copy_creates_independent_board():
    board = Board(10)
    board.place(2, 3, BLACK)

    copied_board = board.copy()
    copied_board.place(4, 5, WHITE)

    assert copied_board.grid[2][3] == BLACK
    assert copied_board.grid[4][5] == WHITE
    assert board.grid[4][5] == EMPTY
    assert board.stone_count == 1


def test_board_compatibility_helpers():
    board = create_board(10)

    assert is_valid_move(board, 2, 3)
    assert make_move(board, 2, 3, BLACK)
    assert not is_valid_move(board, 2, 3)
    assert not make_move(board, 2, 3, WHITE)


def test_make_move_with_raw_grid():
    grid = [[EMPTY] * 10 for _ in range(10)]

    assert make_move(grid, 2, 3, WHITE)
    assert grid[2][3] == WHITE


def test_board_length_and_indexing():
    board = Board(10)

    assert len(board) == 10
    assert board[0][0] == EMPTY


def test_board_string_representation():
    board = Board(10)

    assert isinstance(str(board), str)
    assert len(str(board).splitlines()) == 10
