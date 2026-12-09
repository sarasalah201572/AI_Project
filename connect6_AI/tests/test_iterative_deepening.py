import time

from ai.alpha_beta import iterative_deepening
from ai.minimax import get_valid_moves


def test_iterative_deepening_returns_within_time_limit():
    board = [[0] * 19 for _ in range(19)]
    board[9][9] = 1
    original = [row[:] for row in board]

    start = time.monotonic()
    move = iterative_deepening(board, 2, time_limit=0.25, max_depth=6)
    elapsed = time.monotonic() - start

    assert move in get_valid_moves(board)
    assert elapsed < 1.0
    assert board == original
