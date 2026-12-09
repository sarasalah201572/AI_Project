
import copy
import time

import pygame
import pytest

from ai.alpha_beta import find_best_move_adaptive, find_best_move_alpha_beta
from ai.config import choose_depth, get_search_params
from ai.minimax import find_best_move, get_valid_moves
from game.board import create_board, validate_board_size
from game.constants import (
    DEFAULT_BOARD_SIZE,
    MAX_BOARD_SIZE,
    MIN_BOARD_SIZE,
    WIN_LENGTH,
    WHITE,
)
from game.game_state import GameState
from game.rules import check_win, find_winning_line


def grid(n):
    return [[0] * n for _ in range(n)]


def make_game(board, current_player=WHITE):
    """Convert a raw grid into a valid GameState for AI search."""
    game = GameState(len(board))
    game.board.grid = [row[:] for row in board]
    game.board.stone_count = sum(
        cell != 0 for row in board for cell in row
    )
    game.current_player = current_player
    game.stones_left = 2
    return game


def row_of_five(n, player, row=None):
    """Return a board with five player stones in one middle row."""
    board = grid(n)
    r = n // 2 if row is None else row
    start = (n - 5) // 2

    for col in range(start, start + 5):
        board[r][col] = player

    return board


def row_endings(n, row=None):
    """Legal cells immediately outside a centred five-stone group."""
    r = n // 2 if row is None else row
    start = (n - 5) // 2

    return [
        (r, col)
        for col in (start - 1, start + 5)
        if 0 <= col < n
    ]


# ----------------------------------------------------------------------
# Central configuration and validation
# ----------------------------------------------------------------------

def test_central_constants():
    assert WIN_LENGTH == 6
    assert MIN_BOARD_SIZE == WIN_LENGTH
    assert MAX_BOARD_SIZE == 30
    assert DEFAULT_BOARD_SIZE == 19


@pytest.mark.parametrize("n", [6, 7, 10, 15, 19, MAX_BOARD_SIZE])
def test_create_board_accepts_valid_sizes(n):
    board = create_board(n)
    assert board.n == n
    assert len(board) == n
    assert validate_board_size(n) == n


@pytest.mark.parametrize(
    "n",
    [0, 1, 2, 5, -1, -19, MIN_BOARD_SIZE - 1, MAX_BOARD_SIZE + 1, 1000],
)
def test_invalid_sizes_raise_value_error(n):
    with pytest.raises(ValueError, match="between"):
        validate_board_size(n)

    with pytest.raises(ValueError):
        create_board(n)


@pytest.mark.parametrize("n", [None, "10", 10.0, 10.5, True, []])
def test_invalid_types_raise_type_error(n):
    with pytest.raises(TypeError):
        validate_board_size(n)

    with pytest.raises(TypeError):
        create_board(n)


@pytest.mark.parametrize("n", [1, 5])
def test_boards_too_small_to_hold_a_win_cannot_be_created(n):
    with pytest.raises(ValueError):
        create_board(n)


def test_cli_prompt_reprompts_on_invalid_input(monkeypatch):
    from game.cli import _prompt_board_size

    answers = iter(["", "abc", "-3", "0", "5", "3.5", "999", "10"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))

    assert _prompt_board_size(DEFAULT_BOARD_SIZE) == 10
    assert list(answers) == []


# ----------------------------------------------------------------------
# Adaptive parameters
# ----------------------------------------------------------------------

@pytest.mark.parametrize("n", range(MIN_BOARD_SIZE, MAX_BOARD_SIZE + 1))
def test_search_params_are_usable_at_every_size(n):
    params = get_search_params(n)

    assert params.depth >= 1
    assert params.candidate_radius >= 1
    assert params.max_candidates >= 1
    assert params.time_limit > 0


def test_depth_is_monotonic_non_increasing():
    depths = [
        get_search_params(n).depth
        for n in range(MIN_BOARD_SIZE, MAX_BOARD_SIZE + 1)
    ]

    assert all(
        later <= earlier
        for earlier, later in zip(depths, depths[1:])
    )


@pytest.mark.parametrize(
    "n, expected",
    [
        (8, (5, 2, 10, 2.0)),
        (9, (4, 2, 16, 2.0)),
        (12, (4, 2, 16, 2.0)),
        (13, (3, 1, 14, 2.0)),
        (16, (3, 1, 14, 2.0)),
        (17, (3, 1, 12, 2.0)),
        (22, (3, 1, 12, 2.0)),
        (23, (2, 1, 10, 2.0)),
    ],
)
def test_parameter_boundaries(n, expected):
    params = get_search_params(n)

    assert (
        params.depth,
        params.candidate_radius,
        params.max_candidates,
        params.time_limit,
    ) == expected


@pytest.mark.parametrize("n", [0, 5, MAX_BOARD_SIZE + 1, -1])
def test_get_search_params_rejects_invalid_sizes(n):
    with pytest.raises(ValueError):
        get_search_params(n)


@pytest.mark.parametrize("n", [None, "10", 10.0, True, []])
def test_get_search_params_rejects_invalid_types(n):
    with pytest.raises(TypeError):
        get_search_params(n)


@pytest.mark.parametrize(
    "n", [MIN_BOARD_SIZE, 8, 10, 15, 19, MAX_BOARD_SIZE]
)
def test_choose_depth_matches_config(n):
    assert choose_depth(n) == get_search_params(n).depth


# ----------------------------------------------------------------------
# Move generation
# ----------------------------------------------------------------------

@pytest.mark.parametrize("n", [10, 9])
def test_empty_board_returns_only_the_center(n):
    moves = get_valid_moves(grid(n))

    assert moves == [(n // 2, n // 2)]

    row, col = moves[0]
    assert 0 <= row < n and 0 <= col < n


@pytest.mark.parametrize("n, radius", [(10, 1), (10, 2), (6, 2)])
def test_corner_stone_generates_only_in_bounds_nearby_moves(n, radius):
    board = grid(n)
    board[0][0] = 1

    moves = get_valid_moves(board, radius=radius)

    assert moves

    for row, col in moves:
        assert 0 <= row < n and 0 <= col < n
        assert board[row][col] == 0
        assert max(abs(row), abs(col)) <= radius


def test_center_stone_candidate_counts():
    board = grid(19)
    board[9][9] = 1

    assert len(get_valid_moves(board, radius=1)) == 8
    assert len(get_valid_moves(board, radius=2)) == 24


def test_max_candidates_caps_deterministically():
    board = grid(15)

    for col in range(7, 12):
        board[7][col] = 1

    first = get_valid_moves(board, radius=2, max_candidates=5)
    second = get_valid_moves(board, radius=2, max_candidates=5)

    assert len(first) == 5
    assert first == second
    assert all(board[row][col] == 0 for row, col in first)


def test_occupied_cells_are_never_generated():
    board = grid(10)
    board[5][5] = 1
    board[5][6] = 2
    board[6][6] = 1

    moves = get_valid_moves(board, radius=2)

    assert (5, 5) not in moves
    assert (5, 6) not in moves
    assert (6, 6) not in moves


def test_full_board_has_no_moves_and_adaptive_returns_none():
    board = [
        [1 if (row + col) % 2 == 0 else 2 for col in range(6)]
        for row in range(6)
    ]

    assert get_valid_moves(board) == []

    game = make_game(board)
    assert find_best_move_adaptive(game, WHITE) is None


def test_board_with_one_empty_cell_returns_that_cell():
    board = [
        [1 if (row + col) % 2 == 0 else 2 for col in range(6)]
        for row in range(6)
    ]
    board[3][3] = 0

    assert get_valid_moves(board) == [(3, 3)]

    game = make_game(board)
    assert find_best_move_adaptive(game, WHITE) == (3, 3)


# ----------------------------------------------------------------------
# Behaviour at every supported representative size
# ----------------------------------------------------------------------

@pytest.mark.parametrize("n", [6, 8, 10, 15, 19, 25])
def test_adaptive_ai_takes_a_winning_move(n):
    board = row_of_five(n, player=WHITE)
    game = make_game(board, WHITE)

    move = find_best_move_adaptive(game, WHITE)

    assert move in row_endings(n)


@pytest.mark.parametrize("n", [6, 8, 10, 15, 19, 25])
def test_adaptive_ai_blocks_an_opponent_threat(n):
    board = row_of_five(n, player=1)
    game = make_game(board, WHITE)

    move = find_best_move_adaptive(game, WHITE)

    assert move in row_endings(n)


@pytest.mark.parametrize(
    "n, cells, probe",
    [
        (6, [(0, c) for c in range(6)], (0, 0)),
        (6, [(5, c) for c in range(6)], (5, 5)),
        (6, [(r, 0) for r in range(6)], (5, 0)),
        (6, [(r, 5) for r in range(6)], (0, 5)),
        (6, [(i, i) for i in range(6)], (0, 0)),
        (6, [(i, 5 - i) for i in range(6)], (0, 5)),
        (7, [(0, c) for c in range(6)], (0, 5)),
        (7, [(6, c) for c in range(1, 7)], (6, 6)),
        (7, [(r, 0) for r in range(6)], (5, 0)),
        (7, [(r, 6) for r in range(1, 7)], (6, 6)),
        (7, [(i, i) for i in range(6)], (5, 5)),
        (7, [(i, 6 - i) for i in range(6)], (5, 1)),
    ],
)
def test_winning_lines_near_edges_and_corners(n, cells, probe):
    board = grid(n)

    for row, col in cells:
        board[row][col] = 1

    assert check_win(board, *probe, 1)

    line = find_winning_line(board, *probe, 1)
    assert line is not None and len(line) >= WIN_LENGTH


def _mixed_board(n):
    board = grid(n)
    center = n // 2

    board[center][center] = 1
    board[center - 1][center - 1] = 2
    board[center + 1][center - 2] = 1

    return board


@pytest.mark.parametrize("n", [10, 15, 19, 25])
def test_adaptive_search_finishes_quickly(n):
    board = grid(n)
    board[n // 2][n // 2] = 1
    game = make_game(board, WHITE)

    start = time.perf_counter()
    move = find_best_move_adaptive(game, WHITE)
    elapsed = time.perf_counter() - start

    assert move is not None
    assert elapsed < 5.0


@pytest.mark.parametrize("n", [8, 10])
@pytest.mark.parametrize("position", ["empty", "win", "block", "mixed"])
def test_minimax_and_alpha_beta_agree_with_same_params(n, position):
    if position == "empty":
        board = grid(n)
    elif position == "win":
        board = row_of_five(n, player=WHITE)
    elif position == "block":
        board = row_of_five(n, player=1)
    else:
        board = _mixed_board(n)

    params = get_search_params(n)

    settings = dict(
        depth=2,
        radius=params.candidate_radius,
        max_candidates=params.max_candidates,
    )

    minimax_game = make_game(board, WHITE)
    alpha_beta_game = make_game(board, WHITE)

    minimax_move = find_best_move(
        minimax_game,
        WHITE,
        **settings,
    )

    alpha_beta_move = find_best_move_alpha_beta(
        alpha_beta_game,
        WHITE,
        **settings,
    )

    assert minimax_move == alpha_beta_move


def test_adaptive_search_does_not_mutate_the_board():
    board = row_of_five(10, player=WHITE)
    board[2][2:7] = [1] * 5

    game = make_game(board, WHITE)
    original = copy.deepcopy(game.board.grid)

    find_best_move_adaptive(game, WHITE)

    assert game.board.grid == original


# ----------------------------------------------------------------------
# GUI custom-size input
# ----------------------------------------------------------------------

class _DummyFont:
    def __init__(self, rendered):
        self.rendered = rendered

    def render(self, text, *args, **kwargs):
        self.rendered.append(text)
        return pygame.Surface((10, 10))


@pytest.fixture
def gui_events(monkeypatch):
    """Run choose_board_size without a real display or font subsystem."""
    from interface import game_screen

    rendered = []
    font = _DummyFont(rendered)

    monkeypatch.setattr(pygame.font, "SysFont", lambda *a, **k: font)
    monkeypatch.setattr(pygame.display, "flip", lambda: None)
    monkeypatch.setattr(pygame.draw, "rect", lambda *a, **k: None)

    screen = pygame.Surface((game_screen.WIDTH, game_screen.HEIGHT))

    def script(monkeypatch, batches):
        events = iter(batches)
        monkeypatch.setattr(pygame.event, "get", lambda: next(events, []))
        return game_screen.choose_board_size(screen), rendered

    return script


def test_gui_custom_button_accepts_keys_without_unicode(monkeypatch, gui_events):
    center = (400, 280 + 3 * 100 + 32)

    batches = [
        [pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=center, button=1)],
        [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1)],
        [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_0)],
        [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)],
    ]

    result, _ = gui_events(monkeypatch, batches)

    assert result == 10


def test_gui_custom_button_shows_error_and_backspace_works(
    monkeypatch, gui_events
):
    center = (400, 280 + 3 * 100 + 32)

    batches = [
        [pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=center, button=1)],
        [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_5)],
        [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)],
        [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_BACKSPACE)],
        [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1)],
        [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_0)],
        [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)],
    ]

    result, rendered = gui_events(monkeypatch, batches)

    assert result == 10
    assert any("between 6 and 30" in text for text in rendered)
