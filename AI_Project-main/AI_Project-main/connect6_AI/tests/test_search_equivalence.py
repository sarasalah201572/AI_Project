from ai.alpha_beta import find_best_move_alpha_beta
from ai.minimax import find_best_move


def empty_board():
    return [[0] * 10 for _ in range(10)]


def ai_win_board():
    board = empty_board()
    board[5][2:7] = [2] * 5
    return board


def opponent_threat_board():
    board = empty_board()
    board[5][2:7] = [1] * 5
    return board


def mixed_board():
    board = empty_board()
    board[4][4] = 1
    board[5][5] = 2
    board[3][6] = 1
    return board


def test_minimax_and_alpha_beta_agree_on_empty_board():
    board = empty_board()
    assert find_best_move(board, 2, depth=2) == find_best_move_alpha_beta(
        board, 2, depth=2
    )


def test_minimax_and_alpha_beta_agree_on_winning_board():
    board = ai_win_board()
    assert find_best_move(board, 2, depth=2) == find_best_move_alpha_beta(
        board, 2, depth=2
    )


def test_minimax_and_alpha_beta_agree_on_blocking_board():
    board = opponent_threat_board()
    assert find_best_move(board, 2, depth=2) == find_best_move_alpha_beta(
        board, 2, depth=2
    )


def test_minimax_and_alpha_beta_agree_on_mixed_board():
    board = mixed_board()
    assert find_best_move(board, 2, depth=2) == find_best_move_alpha_beta(
        board, 2, depth=2
    )
