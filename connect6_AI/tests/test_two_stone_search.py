"""Tests for the two-stone Connect-6 turn search (Person 3)."""

import copy

import pytest

from ai.alpha_beta import find_best_move_pair_alpha_beta
from ai.heuristics import heuristic_1, heuristic_2
from ai.minimax import find_best_move_pair
from ai.move_generator import generate_turn_moves
from game.board import Board
from game.rules import check_win


def empty_board(n=10):
    return [[0] * n for _ in range(n)]


def apply_move(board, stones, player):
    for row, col in stones:
        board[row][col] = player
        if check_win(board, row, col, player):
            return True
    return False


def test_opening_move_is_one_stone():
    board = empty_board()
    moves = generate_turn_moves(board, 1)

    assert moves == [((5, 5),)]
    assert find_best_move_pair(board, 1, depth=1) == ((5, 5),)


def test_turn_moves_are_unique_valid_pairs():
    board = empty_board()
    board[6][6] = 1

    moves = generate_turn_moves(
        board, 2, radius=1, max_candidates=8, max_pairs=100
    )

    assert len(moves) == 28  # C(8, 2) neighbours around a lone stone
    assert len(set(moves)) == len(moves)
    for move in moves:
        assert len(move) == 2
        assert move[0] != move[1]
        assert board[move[0][0]][move[0][1]] == 0
        assert board[move[1][0]][move[1][1]] == 0

    # (A, B) and (B, A) must not both occur.
    canonical = {frozenset(move) for move in moves}
    assert len(canonical) == len(moves)


@pytest.mark.parametrize(
    "algorithm", [find_best_move_pair, find_best_move_pair_alpha_beta]
)
def test_ai_completes_six_with_two_stones(algorithm):
    board = empty_board()
    board[5][2:6] = [2, 2, 2, 2]  # four in a row, two stones to place

    move = algorithm(
        board, 2, depth=1, heuristic=heuristic_1,
        max_candidates=8, max_pairs=20,
    )

    assert move is not None
    assert len(move) == 2
    assert apply_move(board, move, 2)


@pytest.mark.parametrize(
    "algorithm", [find_best_move_pair, find_best_move_pair_alpha_beta]
)
def test_ai_can_win_on_first_stone_of_two_stone_turn(algorithm):
    board = empty_board()
    board[5][1:6] = [2, 2, 2, 2, 2]  # one stone wins at either end

    move = algorithm(
        board, 2, depth=1, heuristic=heuristic_1,
        max_candidates=6, max_pairs=10,
    )

    assert move is not None
    first_row, first_col = move[0]
    board[first_row][first_col] = 2
    assert check_win(board, first_row, first_col, 2)


@pytest.mark.parametrize(
    "algorithm", [find_best_move_pair, find_best_move_pair_alpha_beta]
)
def test_ai_blocks_both_ends_of_opponent_five(algorithm):
    board = empty_board()
    board[5][2:7] = [1, 1, 1, 1, 1]  # opponent can win at either end

    move = algorithm(
        board, 2, depth=1, heuristic=heuristic_1,
        max_candidates=8, max_pairs=20,
    )

    assert move is not None
    assert set(move) == {(5, 1), (5, 7)}


@pytest.mark.parametrize("heuristic", [heuristic_1, heuristic_2])
def test_minimax_and_alpha_beta_agree_with_two_stones(heuristic):
    board = empty_board(8)
    board[3][3] = 1
    board[4][4] = 2
    board[2][5] = 1
    board[5][3] = 2

    minimax_stats = {"nodes": 0}
    alpha_stats = {"nodes": 0}
    settings = dict(
        depth=2,
        heuristic=heuristic,
        max_candidates=6,
        max_pairs=12,
        return_score=True,
    )

    mm_move, mm_score = find_best_move_pair(
        board, 2, stats=minimax_stats, **settings
    )
    ab_move, ab_score = find_best_move_pair_alpha_beta(
        board, 2, stats=alpha_stats, **settings
    )

    assert mm_move == ab_move
    assert mm_score == ab_score
    assert alpha_stats["nodes"] < minimax_stats["nodes"]


@pytest.mark.parametrize(
    "algorithm,heuristic",
    [
        (find_best_move_pair, heuristic_1),
        (find_best_move_pair, heuristic_2),
        (find_best_move_pair_alpha_beta, heuristic_1),
        (find_best_move_pair_alpha_beta, heuristic_2),
    ],
)
def test_all_four_algorithm_heuristic_combinations(algorithm, heuristic):
    board = empty_board(8)
    board[3][3] = 1
    board[4][4] = 2
    board[2][5] = 1

    move = algorithm(
        board, 2, depth=1, heuristic=heuristic,
        max_candidates=6, max_pairs=12,
    )

    assert move is not None
    for row, col in move:
        assert board[row][col] == 0


def test_pair_search_accepts_board_object_without_mutation():
    board = Board(8)
    board.place(3, 3, 1)
    board.place(4, 4, 2)
    board.place(2, 5, 1)
    original_grid = [row[:] for row in board.grid]
    original_count = board.stone_count

    move = find_best_move_pair(
        board, 2, depth=1, heuristic=heuristic_1,
        max_candidates=6, max_pairs=10,
    )

    assert move is not None
    assert board.grid == original_grid
    assert board.stone_count == original_count


def test_pair_search_does_not_mutate_the_board():
    board = empty_board(8)
    board[3][3] = 1
    board[4][4] = 2
    board[2][5] = 1
    original = copy.deepcopy(board)

    find_best_move_pair(
        board, 2, depth=2, heuristic=heuristic_1,
        max_candidates=6, max_pairs=12,
    )
    find_best_move_pair_alpha_beta(
        board, 2, depth=2, heuristic=heuristic_2,
        max_candidates=6, max_pairs=12,
    )

    assert board == original
