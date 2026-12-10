from game.game_state import GameState
from game.constants import WHITE
from ai.alpha_beta import find_best_move_alpha_beta


def create_game_with_board(board, current_player=WHITE):
    game = GameState(len(board))
    game.board.grid = [row[:] for row in board]
    game.current_player = current_player
    game.stones_left = 2
    return game


def test_alpha_beta_takes_winning_move():
    board = [[0] * 10 for _ in range(10)]
    board[5][2:7] = [WHITE] * 5
    game = create_game_with_board(board)
    move = find_best_move_alpha_beta(game, ai_player=WHITE, depth=2)
    assert move in [(5, 1), (5, 7)]


def test_alpha_beta_blocks_opponent_winning_move():
    board = [[0] * 10 for _ in range(10)]
    board[5][1:6] = [WHITE, 1, 1, 1, 1]
    game = create_game_with_board(board)
    first_move = find_best_move_alpha_beta(game, ai_player=WHITE, depth=2)
    assert first_move is not None
    game.play(*first_move)

    if first_move != (5, 6):
        second_move = find_best_move_alpha_beta(game, ai_player=WHITE, depth=2)
        assert second_move == (5, 6)


def test_alpha_beta_does_not_change_board():
    board = [[0] * 10 for _ in range(10)]
    board[5][3] = 1
    board[5][4] = 2
    game = create_game_with_board(board)
    original_board = [row[:] for row in game.board.grid]
    find_best_move_alpha_beta(game, ai_player=WHITE, depth=2)
    assert game.board.grid == original_board


def test_alpha_beta_prioritizes_winning_move():
    board = [[0] * 10 for _ in range(10)]
    board[2][2:7] = [WHITE] * 5
    board[6][2:7] = [1] * 5
    game = create_game_with_board(board)
    move = find_best_move_alpha_beta(game, ai_player=WHITE, depth=2)
    assert move in [(2, 1), (2, 7)]



def test_alpha_beta_preserves_complete_game_state():
    game = GameState(10)
    game.play(5, 5)
    game.play(5, 6)

    original_state = (
        [row[:] for row in game.board.grid],
        game.board.stone_count,
        game.current_player,
        game.stones_left,
        game.winner,
        list(game.history),
    )

    find_best_move_alpha_beta(game, ai_player=WHITE, depth=2)

    current_state = (
        [row[:] for row in game.board.grid],
        game.board.stone_count,
        game.current_player,
        game.stones_left,
        game.winner,
        list(game.history),
    )

    assert current_state == original_state
