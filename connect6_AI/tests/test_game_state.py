
import pytest

from game.game_state import GameState
from game.constants import BLACK, WHITE


def test_game_starts_with_black_and_one_stone():
    game = GameState(10)

    assert game.current_player == BLACK
    assert game.stones_left == 1
    assert game.winner is None


def test_white_gets_two_stones_after_black_first_move():
    game = GameState(10)

    game.play(5, 5)

    assert game.current_player == WHITE
    assert game.stones_left == 2


def test_turn_changes_after_two_white_stones():
    game = GameState(10)

    game.play(5, 5)
    game.play(5, 6)
    game.play(6, 6)

    assert game.current_player == BLACK
    assert game.stones_left == 2


def test_winner_is_detected():
    game = GameState(10)

    for col in range(5):
        game.board.grid[5][col] = BLACK

    game.current_player = BLACK
    game.stones_left = 2

    game.play(5, 5)

    assert game.winner == BLACK
    assert game.is_over()


def test_cannot_play_after_winning():
    game = GameState(10)

    for col in range(5):
        game.board.grid[5][col] = BLACK

    game.current_player = BLACK
    game.stones_left = 2
    game.play(5, 5)

    with pytest.raises(ValueError):
        game.play(6, 6)


def test_undo_restores_previous_state():
    game = GameState(10)

    original_player = game.current_player
    original_stones_left = game.stones_left

    game.play(5, 5)
    game.undo()

    assert game.board.grid[5][5] == 0
    assert game.current_player == original_player
    assert game.stones_left == original_stones_left
    assert game.winner is None


def test_copy_creates_independent_game_state():
    game = GameState(10)
    game.play(5, 5)

    copied_game = game.copy()

    assert copied_game.board.grid == game.board.grid
    assert copied_game.current_player == game.current_player
    assert copied_game.stones_left == game.stones_left

    copied_game.play(5, 6)

    assert game.board.grid[5][6] == 0
    assert copied_game.board.grid[5][6] == WHITE
