import time

from game.game_state import GameState
from game.constants import BLACK, WHITE
from ai.alpha_beta import iterative_deepening


def test_iterative_deepening_returns_within_time_limit():
    game = GameState(19)
    game.play(9, 9)

    original_board = [row[:] for row in game.board.grid]
    original_player = game.current_player
    original_stones_left = game.stones_left
    original_stone_count = game.board.stone_count
    original_winner = game.winner
    original_history = list(game.history)

    start = time.monotonic()

    move = iterative_deepening(
        game,
        game.current_player,
        time_limit=0.25,
        max_depth=6
    )

    elapsed = time.monotonic() - start

    assert move is not None
    r, c = move
    assert 0 <= r < game.n
    assert 0 <= c < game.n
    assert game.board.grid[r][c] == 0

    assert elapsed < 1.0
    assert game.board.grid == original_board
    assert game.current_player == original_player
    assert game.stones_left == original_stones_left
    assert game.board.stone_count == original_stone_count
    assert game.winner == original_winner
    assert game.history == original_history