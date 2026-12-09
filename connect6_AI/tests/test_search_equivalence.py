
import pytest

from game.game_state import GameState
from game.constants import WHITE

from ai.alpha_beta import find_best_move_alpha_beta
from ai.minimax import find_best_move
from ai.heuristics import heuristic_1, heuristic_2


HEURISTICS = [heuristic_1, heuristic_2]


def create_game(board):
    game = GameState(len(board))
    game.board.grid = [row[:] for row in board]
    game.current_player = WHITE
    game.stones_left = 2
    return game


def empty_board():
    return [[0] * 10 for _ in range(10)]


def ai_win_board():
    board = empty_board()
    board[5][2:7] = [WHITE] * 5
    return board


def opponent_threat_board():
    board = empty_board()
    board[5][2:7] = [1] * 5
    return board


def mixed_board():
    board = empty_board()
    board[4][4] = 1
    board[5][5] = WHITE
    board[3][6] = 1
    return board


@pytest.mark.parametrize("heuristic", HEURISTICS)
def test_minimax_and_alpha_beta_agree_on_empty_board(heuristic):
    game = create_game(empty_board())

    minimax_move = find_best_move(
        game.copy(), WHITE, depth=2, heuristic=heuristic
    )
    alpha_beta_move = find_best_move_alpha_beta(
        game.copy(), WHITE, depth=2, heuristic=heuristic
    )

    assert minimax_move == alpha_beta_move


@pytest.mark.parametrize("heuristic", HEURISTICS)
def test_minimax_and_alpha_beta_agree_on_winning_board(heuristic):
    game = create_game(ai_win_board())

    minimax_move = find_best_move(
        game.copy(), WHITE, depth=2, heuristic=heuristic
    )
    alpha_beta_move = find_best_move_alpha_beta(
        game.copy(), WHITE, depth=2, heuristic=heuristic
    )

    assert minimax_move == alpha_beta_move


@pytest.mark.parametrize("heuristic", HEURISTICS)
def test_minimax_and_alpha_beta_agree_on_blocking_board(heuristic):
    game = create_game(opponent_threat_board())

    minimax_move = find_best_move(
        game.copy(), WHITE, depth=2, heuristic=heuristic
    )
    alpha_beta_move = find_best_move_alpha_beta(
        game.copy(), WHITE, depth=2, heuristic=heuristic
    )

    assert minimax_move == alpha_beta_move


@pytest.mark.parametrize("heuristic", HEURISTICS)
def test_minimax_and_alpha_beta_agree_on_mixed_board(heuristic):
    game = create_game(mixed_board())

    minimax_move = find_best_move(
        game.copy(), WHITE, depth=2, heuristic=heuristic
    )
    alpha_beta_move = find_best_move_alpha_beta(
        game.copy(), WHITE, depth=2, heuristic=heuristic
    )

    assert minimax_move == alpha_beta_move
