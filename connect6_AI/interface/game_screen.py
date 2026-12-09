
import threading

import pygame

from game.constants import (
    BLACK,
    WHITE,
    DEFAULT_BOARD_SIZE,
    MAX_BOARD_SIZE,
    MIN_BOARD_SIZE,
)
from game.game_state import GameState
from game.validation import validate_board_size
from ai.alpha_beta import find_best_move_adaptive
from ai.config import choose_depth  # re-exported for existing callers


WIDTH = 800
HEIGHT = 800

BOARD_SIZES = [10, 15, DEFAULT_BOARD_SIZE]

BACKGROUND = (222, 184, 135)
LINE_COLOR = (70, 45, 25)
BLACK_COLOR = (20, 20, 20)
WHITE_COLOR = (245, 245, 245)


DIGIT_KEYS = {
    getattr(pygame, f"K_{digit}"): str(digit) for digit in range(10)
}
DIGIT_KEYS.update(
    {getattr(pygame, f"K_KP{digit}"): str(digit) for digit in range(10)}
)


def _event_digit(event):
    unicode = getattr(event, "unicode", "") or ""
    if len(unicode) == 1 and unicode in "0123456789":
        return unicode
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

        title = font.render("Choose Board Size", True, BLACK_COLOR)
        screen.blit(
            title,
            (WIDTH // 2 - title.get_width() // 2, 180)
        )

        if message:
            warning = button_font.render(message, True, LINE_COLOR)
            screen.blit(
                warning,
                (WIDTH // 2 - warning.get_width() // 2, 220)
            )

        buttons = []

        for i, size in enumerate(BOARD_SIZES):
            rect = pygame.Rect(
                WIDTH // 2 - 100,
                280 + i * 100,
                200,
                65
            )

            pygame.draw.rect(
                screen, LINE_COLOR, rect, border_radius=10
            )

            text = button_font.render(
                f"{size} x {size}", True, WHITE_COLOR
            )

            screen.blit(
                text,
                (
                    rect.centerx - text.get_width() // 2,
                    rect.centery - text.get_height() // 2
                )
            )

            buttons.append((rect, size))

        custom_rect = pygame.Rect(
            WIDTH // 2 - 100,
            280 + len(BOARD_SIZES) * 100,
            200,
            65
        )

        pygame.draw.rect(
            screen,
            WHITE_COLOR if custom_active else LINE_COLOR,
            custom_rect,
            border_radius=10,
        )
        pygame.draw.rect(
            screen, LINE_COLOR, custom_rect, 2, border_radius=10
        )

        label = f"Custom: {custom_text}_" if custom_active else "Custom"
        custom_label = button_font.render(
            label,
            True,
            LINE_COLOR if custom_active else WHITE_COLOR
        )

        screen.blit(
            custom_label,
            (
                custom_rect.centerx - custom_label.get_width() // 2,
                custom_rect.centery - custom_label.get_height() // 2
            )
        )

        if custom_active:
            prompt = small_font.render(
                "Type digits, Enter to confirm, Esc to cancel",
                True,
                LINE_COLOR,
            )
            screen.blit(
                prompt,
                (WIDTH // 2 - prompt.get_width() // 2, 700)
            )
        else:
            hint = button_font.render(
                f"Allowed: {MIN_BOARD_SIZE}-{MAX_BOARD_SIZE}",
                True,
                LINE_COLOR,
            )
            screen.blit(
                hint,
                (WIDTH // 2 - hint.get_width() // 2, 665)
            )

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for rect, size in buttons:
                    if rect.collidepoint(event.pos):
                        try:
                            return validate_board_size(size)
                        except (TypeError, ValueError) as exc:
                            message = str(exc)
                            custom_active = False
                        break
                else:
                    if custom_rect.collidepoint(event.pos):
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
                if not custom_text:
                    message = "Enter a board size"
                else:
                    try:
                        return validate_board_size(int(custom_text))
                    except (TypeError, ValueError) as exc:
                        message = str(exc)

            else:
                digit = _event_digit(event)
                if digit is not None:
                    custom_text += digit
                    message = ""


def draw_board(
    screen,
    board,
    current_player,
    winner,
    cell_size,
    margin,
    stones_left,
    status_message=""
):
    screen.fill(BACKGROUND)

    size = len(board)
    font = pygame.font.SysFont(None, 32)

    if winner:
        message = f"Player {winner} Wins!"
    elif status_message:
        message = status_message
    elif current_player == WHITE:
        message = f"Computer's Turn - {stones_left} stone(s) left"
    else:
        message = f"Your Turn - {stones_left} stone(s) left"

    text = font.render(message, True, BLACK_COLOR)
    screen.blit(
        text,
        (WIDTH // 2 - text.get_width() // 2, 25)
    )

    board_end = margin + (size - 1) * cell_size

    for i in range(size):
        position = margin + i * cell_size

        pygame.draw.line(
            screen, LINE_COLOR,
            (margin, position),
            (board_end, position), 2
        )

        pygame.draw.line(
            screen, LINE_COLOR,
            (position, margin),
            (position, board_end), 2
        )

    for row in range(size):
        for col in range(size):
            if board[row][col] != 0:
                x = margin + col * cell_size
                y = margin + row * cell_size

                color = (
                    BLACK_COLOR if board[row][col] == BLACK
                    else WHITE_COLOR
                )

                pygame.draw.circle(
                    screen,
                    color,
                    (x, y),
                    max(3, cell_size // 2 - 2)
                )

                pygame.draw.circle(
                    screen,
                    LINE_COLOR,
                    (x, y),
                    max(3, cell_size // 2 - 2),
                    1
                )


def run_game():
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Connect6")

    board_size = choose_board_size(screen)

    if board_size is None:
        pygame.quit()
        return

    game = GameState(validate_board_size(board_size))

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
    status_message = ""

    def start_ai_search():
        snapshot = game.copy()

        def worker():
            try:
                move = find_best_move_adaptive(snapshot, WHITE)
                ai_result["move"] = move
            except Exception as exc:
                ai_result["error"] = str(exc)

        return threading.Thread(target=worker, daemon=True)

    while running:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and not game.is_over()
                and game.current_player == BLACK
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
                            game.play(row, col)
                            status_message = ""
                            print(f"Player placed a stone at ({row}, {col})")

                        except ValueError as exc:
                            print(f"Invalid move: {exc}")

                        if (
                            not game.is_over()
                            and game.current_player == WHITE
                        ):
                            ai_thinking = True
                            ai_start_time = pygame.time.get_ticks()
                            ai_result.clear()

                            ai_thread = start_ai_search()
                            ai_thread.start()

        if (
            ai_thinking
            and ai_result
            and pygame.time.get_ticks() - ai_start_time >= min_visual_delay
        ):

            if "error" in ai_result:
                status_message = f"AI Error: {ai_result['error']}"
                print(status_message)
                ai_thinking = False

            else:
                ai_move = ai_result.get("move")

                if ai_move is not None and not game.is_over():
                    try:
                        game.play(*ai_move)
                        status_message = ""
                        print(f"AI placed a stone at {ai_move}")

                    except ValueError as exc:
                        status_message = f"Invalid AI move: {exc}"
                        print(status_message)
                        ai_thinking = False

                else:
                    ai_thinking = False
                    status_message = "AI could not find a move."

                if (
                    ai_thinking
                    and not game.is_over()
                    and game.current_player == WHITE
                ):
                    ai_result.clear()
                    ai_start_time = pygame.time.get_ticks()

                    ai_thread = start_ai_search()
                    ai_thread.start()

                else:
                    ai_thinking = False

            if ai_thread is not None:
                ai_thread.join(0)
                ai_thread = None

        if game.is_over() and game.winner is None:
            status_message = "Draw - Board is full!"

        draw_board(
            screen,
            game.board.grid,
            game.current_player,
            game.winner,
            cell_size,
            margin,
            game.stones_left,
            status_message,
        )

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
