import threading
import pygame

from ai.config import get_search_params
from ai.minimax import find_best_move
from ai.alpha_beta import iterative_deepening
from ai.heuristics import heuristic_1, heuristic_2

from game.game_state import GameState
from game.constants import (
    DEFAULT_BOARD_SIZE,
    MAX_BOARD_SIZE,
    MIN_BOARD_SIZE,
    WHITE as WHITE_PLAYER,
)
from game.validation import validate_board_size

def choose_depth(board_size):
    return get_search_params(board_size).depth


WIDTH = 800
HEIGHT = 800

# from Claude: new constant, the width of the side panel (the game window is WIDTH + PANEL_WIDTH)
PANEL_WIDTH = 250

BOARD_SIZES = [10, 15, DEFAULT_BOARD_SIZE]

BACKGROUND = (222, 184, 135)
LINE_COLOR = (70, 45, 25)
BLACK = (20, 20, 20)
WHITE = (245, 245, 245)


DIGIT_KEYS = {}
for digit in range(10):
    DIGIT_KEYS[getattr(pygame, "K_" + str(digit))] = str(digit)
    DIGIT_KEYS[getattr(pygame, "K_KP" + str(digit))] = str(digit)


def _event_digit(event):
    text = getattr(event, "unicode", "") or ""

    if len(text) == 1 and text in "0123456789":
        return text

    return DIGIT_KEYS.get(getattr(event, "key", None))


def choose_board_size(screen):
    font = pygame.font.SysFont(None, 48)
    button_font = pygame.font.SysFont(None, 36)
    small_font = pygame.font.SysFont(None, 24)

    message = ""
    custom_active = False
    custom_text = ""

    while True:
        screen.fill(BACKGROUND)

        title = font.render("Choose Board Size", True, BLACK)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 180))

        if message:
            warning = button_font.render(message, True, LINE_COLOR)
            screen.blit(
                warning,
                (WIDTH // 2 - warning.get_width() // 2, 220),
            )

        buttons = []

        for i, size in enumerate(BOARD_SIZES):
            rect = pygame.Rect(
                WIDTH // 2 - 100,
                280 + i * 100,
                200,
                65,
            )

            pygame.draw.rect(screen, LINE_COLOR, rect, border_radius=10)

            text = button_font.render(
                str(size) + " x " + str(size),
                True,
                WHITE,
            )

            screen.blit(
                text,
                (
                    rect.centerx - text.get_width() // 2,
                    rect.centery - text.get_height() // 2,
                ),
            )

            buttons.append((rect, size))

        custom_rect = pygame.Rect(
            WIDTH // 2 - 100,
            280 + len(BOARD_SIZES) * 100,
            200,
            65,
        )

        if custom_active:
            button_color = WHITE
            label = "Custom: " + custom_text + "_"
            label_color = LINE_COLOR
        else:
            button_color = LINE_COLOR
            label = "Custom"
            label_color = WHITE

        pygame.draw.rect(screen, button_color, custom_rect, border_radius=10)
        pygame.draw.rect(screen, LINE_COLOR, custom_rect, 2, border_radius=10)

        custom_label = button_font.render(label, True, label_color)

        screen.blit(
            custom_label,
            (
                custom_rect.centerx - custom_label.get_width() // 2,
                custom_rect.centery - custom_label.get_height() // 2,
            ),
        )

        if custom_active:
            prompt = small_font.render(
                "Type digits, Enter to confirm, Esc to cancel",
                True,
                LINE_COLOR,
            )

            screen.blit(
                prompt,
                (WIDTH // 2 - prompt.get_width() // 2, 700),
            )
        else:
            hint = button_font.render(
                "Allowed: " + str(MIN_BOARD_SIZE) + "-" + str(MAX_BOARD_SIZE),
                True,
                LINE_COLOR,
            )

            screen.blit(
                hint,
                (WIDTH // 2 - hint.get_width() // 2, 665),
            )

        pygame.display.flip()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return None

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                clicked_button = False

                for rect, size in buttons:
                    if rect.collidepoint(event.pos):
                        clicked_button = True

                        try:
                            return validate_board_size(size)

                        except (TypeError, ValueError) as error:
                            message = str(error)
                            custom_active = False

                        break

                if not clicked_button and custom_rect.collidepoint(event.pos):
                    custom_active = True
                    custom_text = ""
                    message = ""

            if not custom_active or event.type != pygame.KEYDOWN:
                continue

            key = getattr(event, "key", None)

            if key == pygame.K_ESCAPE:
                custom_active = False
                custom_text = ""
                message = ""

            elif key == pygame.K_BACKSPACE:
                custom_text = custom_text[:-1]
                message = ""

            elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):

                if custom_text == "":
                    message = "Enter a board size"

                else:
                    try:
                        return validate_board_size(int(custom_text))

                    except (TypeError, ValueError) as error:
                        message = str(error)

            else:
                digit = _event_digit(event)

                if digit is not None:
                    custom_text += digit
                    message = ""


def choose_algorithm(screen):
    font = pygame.font.SysFont(None, 48)
    button_font = pygame.font.SysFont(None, 38)

    algorithms = [
        ("Minimax", "minimax"),
        ("Alpha-Beta", "alpha_beta"),
    ]

    buttons = []

    for i, (label, value) in enumerate(algorithms):
        rect = pygame.Rect(
            WIDTH // 2 - 150,
            300 + i * 110,
            300,
            70,
        )

        buttons.append((rect, value))

    while True:
        screen.fill(BACKGROUND)

        title = font.render("Choose Search Algorithm", True, BLACK)

        screen.blit(
            title,
            (WIDTH // 2 - title.get_width() // 2, 190),
        )

        for (rect, value), (label, _) in zip(buttons, algorithms):

            pygame.draw.rect(screen, LINE_COLOR, rect, border_radius=10)

            text = button_font.render(label, True, WHITE)

            screen.blit(
                text,
                (
                    rect.centerx - text.get_width() // 2,
                    rect.centery - text.get_height() // 2,
                ),
            )

        pygame.display.flip()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return None

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                for rect, value in buttons:

                    if rect.collidepoint(event.pos):
                        return value


def choose_heuristic(screen):
    font = pygame.font.SysFont(None, 48)
    button_font = pygame.font.SysFont(None, 38)
    small_font = pygame.font.SysFont(None, 25)

    heuristics = [
        (
            "Heuristic 1",
            "heuristic_1",
            "Counts stones in each window",
        ),
        (
            "Heuristic 2",
            "heuristic_2",
            "Considers threats and open ends",
        ),
    ]

    buttons = []

    for i, (label, value, description) in enumerate(heuristics):

        rect = pygame.Rect(
            WIDTH // 2 - 170,
            290 + i * 130,
            340,
            75,
        )

        buttons.append((rect, value))

    while True:
        screen.fill(BACKGROUND)

        title = font.render("Choose Heuristic", True, BLACK)

        screen.blit(
            title,
            (WIDTH // 2 - title.get_width() // 2, 170),
        )

        for (rect, value), (label, _, description) in zip(
            buttons,
            heuristics,
        ):

            pygame.draw.rect(screen, LINE_COLOR, rect, border_radius=10)

            text = button_font.render(label, True, WHITE)

            screen.blit(
                text,
                (
                    rect.centerx - text.get_width() // 2,
                    rect.centery - text.get_height() // 2,
                ),
            )

            description_text = small_font.render(
                description,
                True,
                BLACK,
            )

            screen.blit(
                description_text,
                (
                    WIDTH // 2 - description_text.get_width() // 2,
                    rect.bottom + 8,
                ),
            )

        pygame.display.flip()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return None

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                for rect, value in buttons:

                    if rect.collidepoint(event.pos):
                        return value


def get_restart_button():
    return pygame.Rect(WIDTH // 2 - 90, HEIGHT - 65, 180, 45)


# from Claude: new function, the rectangle of the algorithm button in the side panel
def get_algorithm_button():
    return pygame.Rect(WIDTH + 25, 150, PANEL_WIDTH - 50, 60)


# from Claude: new function, the rectangle of the heuristic button in the side panel
def get_heuristic_button():
    return pygame.Rect(WIDTH + 25, 270, PANEL_WIDTH - 50, 60)


# from Claude: new function, draws the side panel with the two buttons
def draw_panel(screen, algorithm, heuristic_name, ai_thinking):
    panel_rect = pygame.Rect(WIDTH, 0, PANEL_WIDTH, HEIGHT)
    pygame.draw.rect(screen, (200, 160, 110), panel_rect)
    pygame.draw.line(screen, LINE_COLOR, (WIDTH, 0), (WIDTH, HEIGHT), 2)

    title_font = pygame.font.SysFont(None, 32)
    button_font = pygame.font.SysFont(None, 28)
    small_font = pygame.font.SysFont(None, 22)

    title = title_font.render("AI Settings", True, BLACK)
    screen.blit(title, (WIDTH + PANEL_WIDTH // 2 - title.get_width() // 2, 70))

    if algorithm == "minimax":
        algorithm_label = "Minimax"
    else:
        algorithm_label = "Alpha-Beta"

    if heuristic_name == "heuristic_1":
        heuristic_label = "Heuristic 1"
    else:
        heuristic_label = "Heuristic 2"

    # the buttons look grey while the AI is thinking
    if ai_thinking:
        button_color = (130, 110, 90)
    else:
        button_color = LINE_COLOR

    buttons = [
        (get_algorithm_button(), "Algorithm", algorithm_label),
        (get_heuristic_button(), "Heuristic", heuristic_label),
    ]

    for rect, name, value in buttons:
        name_text = small_font.render(name, True, BLACK)
        screen.blit(name_text, (rect.x, rect.y - 22))

        pygame.draw.rect(screen, button_color, rect, border_radius=10)

        value_text = button_font.render(value, True, WHITE)
        screen.blit(
            value_text,
            (
                rect.centerx - value_text.get_width() // 2,
                rect.centery - value_text.get_height() // 2,
            ),
        )

    if ai_thinking:
        hint = "Wait for the AI..."
    else:
        hint = "Click a button to change"

    hint_text = small_font.render(hint, True, BLACK)
    screen.blit(hint_text, (WIDTH + PANEL_WIDTH // 2 - hint_text.get_width() // 2, 370))


def draw_board(
    screen,
    board,
    current_player,
    winner,
    cell_size,
    margin,
    algorithm,
    heuristic_name,
    is_draw,
):
    screen.fill(BACKGROUND)

    size = len(board)
    font = pygame.font.SysFont(None, 30)

    if winner is not None:
        message = "Player " + str(winner) + " Wins!"

    elif is_draw:
        message = "Draw! Board is Full"

    elif current_player == WHITE_PLAYER:
        message = "Computer is thinking..."

    else:
        message = "Your Turn"

    text = font.render(message, True, BLACK)

    screen.blit(
        text,
        (WIDTH // 2 - text.get_width() // 2, 20),
    )

    info_font = pygame.font.SysFont(None, 23)

    info = (
        "Algorithm: "
        + algorithm
        + " | "
        + "Heuristic: "
        + heuristic_name
    )

    info_text = info_font.render(info, True, BLACK)

    screen.blit(
        info_text,
        (WIDTH // 2 - info_text.get_width() // 2, 55),
    )

    board_end = margin + (size - 1) * cell_size

    for i in range(size):

        position = margin + i * cell_size

        pygame.draw.line(
            screen,
            LINE_COLOR,
            (margin, position),
            (board_end, position),
            2,
        )

        pygame.draw.line(
            screen,
            LINE_COLOR,
            (position, margin),
            (position, board_end),
            2,
        )

    for row in range(size):

        for col in range(size):

            if board[row][col] != 0:

                x = margin + col * cell_size
                y = margin + row * cell_size

                if board[row][col] == 1:
                    color = BLACK

                else:
                    color = WHITE

                radius = max(3, cell_size // 2 - 2)

                pygame.draw.circle(
                    screen,
                    color,
                    (x, y),
                    radius,
                )

                pygame.draw.circle(
                    screen,
                    LINE_COLOR,
                    (x, y),
                    radius,
                    1,
                )

    if winner is not None or is_draw:

        restart_button = get_restart_button()

        pygame.draw.rect(
            screen,
            (70, 130, 180),
            restart_button,
            border_radius=10,
        )

        restart_font = pygame.font.SysFont(None, 30)

        restart_text = restart_font.render(
            "Restart",
            True,
            WHITE,
        )

        screen.blit(
            restart_text,
            (
                restart_button.centerx - restart_text.get_width() // 2,
                restart_button.centery - restart_text.get_height() // 2,
            ),
        )


def run_game():
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Connect6")

    board_size = choose_board_size(screen)

    if board_size is None:
        pygame.quit()
        return

    algorithm = choose_algorithm(screen)

    if algorithm is None:
        pygame.quit()
        return

    heuristic_name = choose_heuristic(screen)

    if heuristic_name is None:
        pygame.quit()
        return

    heuristics = {
        "heuristic_1": heuristic_1,
        "heuristic_2": heuristic_2,
    }

    selected_heuristic = heuristics[heuristic_name]

    # from Claude: make the window wider so the side panel fits (the startup screens still use the normal width)
    screen = pygame.display.set_mode((WIDTH + PANEL_WIDTH, HEIGHT))

    search_params = get_search_params(board_size)

    game_state = GameState(board_size)
    board = game_state.board

    margin = 100
    available_space = WIDTH - 2 * margin
    cell_size = available_space // (board_size - 1)

    running = True
    clock = pygame.time.Clock()

    ai_thinking = False
    ai_start_time = 0
    ai_result = {}
    ai_thread = None

    min_visual_delay = 150

    def start_ai_search():

        snapshot = game_state.copy()

        def worker():

            try:

                if algorithm == "minimax":

                    ai_result["move"] = find_best_move(
                        snapshot,
                        WHITE_PLAYER,
                        depth=search_params.depth,
                        radius=search_params.candidate_radius,
                        max_candidates=search_params.max_candidates,
                        heuristic=selected_heuristic,
                    )

                elif algorithm == "alpha_beta":

                    ai_result["move"] = iterative_deepening(
                        snapshot,
                        WHITE_PLAYER,
                        max_depth=search_params.depth,
                        radius=search_params.candidate_radius,
                        max_candidates=search_params.max_candidates,
                        heuristic=selected_heuristic,
                        time_limit=search_params.time_limit,
                    )

            except Exception as error:

                ai_result["error"] = str(error)
                ai_result["move"] = None

        return threading.Thread(
            target=worker,
            daemon=True,
        )

    while running:

        is_draw = game_state.is_over() and game_state.winner is None

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False
                continue

            # from Claude: new part, clicking the panel buttons changes the algorithm / heuristic
            # it is ignored while the AI is thinking, the change is used in the next AI search
            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and not ai_thinking
            ):
                if get_algorithm_button().collidepoint(event.pos):
                    if algorithm == "minimax":
                        algorithm = "alpha_beta"
                    else:
                        algorithm = "minimax"
                    continue

                if get_heuristic_button().collidepoint(event.pos):
                    if heuristic_name == "heuristic_1":
                        heuristic_name = "heuristic_2"
                    else:
                        heuristic_name = "heuristic_1"
                    selected_heuristic = heuristics[heuristic_name]
                    continue

            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and (game_state.winner is not None or is_draw)
                and get_restart_button().collidepoint(event.pos)
            ):

                game_state = GameState(board_size)
                board = game_state.board

                ai_thinking = False
                ai_result.clear()

                if ai_thread is not None:
                    ai_thread.join(0)
                    ai_thread = None

                continue

            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and game_state.winner is None
                and not is_draw
                and game_state.current_player == 1
                and not ai_thinking
            ):

                mouse_x, mouse_y = event.pos

                col = round((mouse_x - margin) / cell_size)
                row = round((mouse_y - margin) / cell_size)

                if 0 <= row < board_size and 0 <= col < board_size:

                    x = margin + col * cell_size
                    y = margin + row * cell_size

                    if (
                        abs(mouse_x - x) <= cell_size // 2
                        and abs(mouse_y - y) <= cell_size // 2
                    ):

                        try:

                            game_state.play(row, col)

                            if (
                                game_state.current_player == WHITE_PLAYER
                                and game_state.winner is None
                                and not game_state.is_over()
                            ):

                                ai_thinking = True
                                ai_start_time = pygame.time.get_ticks()

                                ai_result.clear()

                                ai_thread = start_ai_search()
                                ai_thread.start()

                        except ValueError:
                            pass

        if (
            ai_thinking
            and "move" in ai_result
            and pygame.time.get_ticks() - ai_start_time >= min_visual_delay
        ):

            ai_move = ai_result["move"]
            move_played = False

            if ai_move is not None:

                ai_row, ai_col = ai_move

                try:

                    game_state.play(ai_row, ai_col)
                    move_played = True

                except ValueError:
                    pass

            ai_thinking = False

            if ai_thread is not None:
                ai_thread.join(0)
                ai_thread = None

            if (
                move_played
                and game_state.current_player == WHITE_PLAYER
                and game_state.winner is None
                and not game_state.is_over()
            ):

                ai_thinking = True
                ai_start_time = pygame.time.get_ticks()

                ai_result.clear()

                ai_thread = start_ai_search()
                ai_thread.start()

            elif ai_result.get("error"):

                print("AI search error:", ai_result["error"])

        is_draw = game_state.is_over() and game_state.winner is None

        draw_board(
            screen,
            board,
            game_state.current_player,
            game_state.winner,
            cell_size,
            margin,
            algorithm,
            heuristic_name,
            is_draw,
        )

        # from Claude: draw the side panel on top, after the board
        draw_panel(screen, algorithm, heuristic_name, ai_thinking)

        pygame.display.flip()
        clock.tick(60)

    if ai_thread is not None and ai_thread.is_alive():
        ai_thread.join(0.2)

    pygame.quit()


if __name__ == "__main__":
    run_game()