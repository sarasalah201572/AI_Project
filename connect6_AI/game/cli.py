#play the game in the terminal

import importlib
import sys

from .constants import BLACK, MAX_BOARD_SIZE, MIN_BOARD_SIZE, PLAYER_NAMES, SYMBOLS, WHITE
from .game_state import GameState
from .validation import validate_board_size


def _read_line(prompt):
    try:
        return input(prompt)
    except EOFError:
        print()
        return None


def _prompt_board_size(default):
    prompt = f"Board size ({MIN_BOARD_SIZE}-{MAX_BOARD_SIZE}) [{default}]: "

    while True:
        raw = _read_line(prompt)

        if raw is None:
            return None

        raw = raw.strip()

        if not raw:
            print("Please enter a whole number; empty input is not a size.")
            continue

        try:
            n = int(raw)
        except ValueError:
            print("Please enter a whole number.")
            continue

        try:
            return validate_board_size(n)
        except (TypeError, ValueError) as exc:
            print(exc)


def _ai_move(game, player):
    #dynamic import
    module = importlib.import_module("ai.alpha_beta")
    return module.find_best_move_adaptive(game, player)


def _print_board(board):
    width = len(str(board.n - 1))
    header = " " * (width + 1)

    for c in range(board.n):
        header += f"{c:>{width}} "
    print(header.rstrip())

    for r in range(board.n):
        cells = []

        for c in range(board.n):
            cells.append(f"{SYMBOLS[board.grid[r][c]]:>{width}}")

        print(f"{r:>{width}} {' '.join(cells)}")


def _describe_player(player):
    symbol = SYMBOLS[player]
    return f"{PLAYER_NAMES[player]} ({symbol})"


def _parse_coordinates(raw):
    parts = raw.replace(",", " ").split()

    if len(parts) != 2:
        raise ValueError("enter exactly two integers, for example: 9 9")

    try:
        r = int(parts[0])
        c = int(parts[1])
    except ValueError:
        raise ValueError("coordinates must be whole numbers") from None

    return r, c


def main():
    ai_mode = "--ai" in sys.argv[1:]

    print("Connect-6 terminal demo")
    print("Place six stones in a row. Black starts with 1 stone, then 2 per turn.")

    if ai_mode:
        print("AI mode: you are Black, the computer is White.")

    print("Commands: 'undo' removes the last stone, 'quit' exits.\n")

    default_size = GameState().board.n
    board_size = _prompt_board_size(default_size)

    if board_size is None:
        print("Goodbye.")
        return

    game = GameState(board_size)

    while not game.is_over():
        _print_board(game.board)

        print(
            f"{_describe_player(game.current_player)} to move: "
            f"place {game.stones_left} stone(s)."
        )

        if ai_mode and game.current_player == WHITE:
            while not game.is_over() and game.current_player == WHITE:
                move = _ai_move(game, game.current_player)

                if move is None:
                    print("AI could not find a legal move.")
                    return

                try:
                    game.play(*move)
                except ValueError as exc:
                    print(f"AI returned an invalid move: {exc}")
                    return

                print(f"AI played: {move[0]} {move[1]}")

            continue

        raw = _read_line("Enter 'row col' (0-indexed), 'undo', or 'quit': ")

        if raw is None:
            print("Goodbye.")
            return

        raw = raw.strip()

        if not raw:
            continue

        command = raw.lower()

        if command in ("q", "quit", "exit"):
            print("Goodbye.")
            return

        if command in ("u", "undo"):
            try:
                game.undo()
            except IndexError:
                print("There are no moves to undo.")
            else:
                print("Last stone removed.")

            continue

        try:
            r, c = _parse_coordinates(raw)
            game.play(r, c)
        except ValueError as exc:
            print(f"Illegal move: {exc}")
            continue

    _print_board(game.board)

    if game.winner is None:
        print("Draw - the board is full and nobody connected six.")
    else:
        print(f"{_describe_player(game.winner)} wins!")


if __name__ == "__main__":
    main()
