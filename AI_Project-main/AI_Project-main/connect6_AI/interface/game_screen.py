
import threading
import pygame

from game.game_state import GameState
from game.constants import DEFAULT_BOARD_SIZE, MAX_BOARD_SIZE, MIN_BOARD_SIZE
from game.validation import validate_board_size
from ai.alpha_beta import find_best_move_adaptive
from ai.config import choose_depth


WIDTH = 800
HEIGHT = 800

BOARD_SIZES = [10, 15, DEFAULT_BOARD_SIZE]

BACKGROUND = (222, 184, 135)
LINE_COLOR = (70, 45, 25)
BLACK = (20, 20, 20)
WHITE = (245, 245, 245)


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

        title = font.render("Choose Board Size", True, BLACK)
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
                f"{size} x {size}",
                True,
                WHITE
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
            WHITE if custom_active else LINE_COLOR,
            custom_rect,
            border_radius=10,
        )
        pygame.draw.rect(
            screen, LINE_COLOR, custom_rect, 2, border_radius=10
        )

        label = f"Custom: {custom_text}_" if custom_active else "Custom"
        custom_label = button_font.render(
            label, True, LINE_COLOR if custom_active else WHITE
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


def get_restart_button():
    return pygame.Rect(
        WIDTH // 2 - 90,
        HEIGHT - 65,
        180,
        45
    )


def draw_board(screen, board, current_player, winner, cell_size, margin):
    screen.fill(BACKGROUND)

    size = len(board)
    font = pygame.font.SysFont(None, 32)

    if winner:
        message = f"Player {winner} Wins!"
    elif current_player == 2:
        message = "Computer is thinking..."
    else:
        message = "Your Turn"

    text = font.render(message, True, BLACK)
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

                color = BLACK if board[row][col] == 1 else WHITE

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

    if winner:
        restart_button = get_restart_button()

        pygame.draw.rect(
            screen,
            (70, 130, 180),
            restart_button,
            border_radius=10
        )

        restart_font = pygame.font.SysFont(None, 30)
        restart_text = restart_font.render("Restart", True, WHITE)

        screen.blit(
            restart_text,
            (
                restart_button.centerx - restart_text.get_width() // 2,
                restart_button.centery - restart_text.get_height() // 2
            )
        )


def run_game():
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Connect6")

    board_size = choose_board_size(screen)

    if board_size is None:
        pygame.quit()
        return

    game_state = GameState(validate_board_size(board_size))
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
        snapshot = [row[:] for row in board]

        def worker():
            ai_result["move"] = find_best_move_adaptive(snapshot, 2)

        return threading.Thread(target=worker, daemon=True)

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                continue

            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and game_state.winner is not None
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
                                game_state.current_player == 2
                                and game_state.winner is None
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
                and game_state.current_player == 2
                and game_state.winner is None
            ):
                ai_thinking = True
                ai_start_time = pygame.time.get_ticks()
                ai_result.clear()
                ai_thread = start_ai_search()
                ai_thread.start()

        draw_board(
            screen,
            board,
            game_state.current_player,
            game_state.winner,
            cell_size,
            margin,
        )

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()




