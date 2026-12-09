"""Entry point: start the pygame GUI, or the terminal demo if unavailable."""
# this is test comment 
if __name__ == "__main__":
    try:
        from interface.game_screen import run_game
    except ImportError as exc:
        print(f"Pygame GUI unavailable ({exc}). Starting the terminal demo instead.")
        print()
        from game.cli import main as run_game

        run_game()
    else:
        try:
            run_game()
        except Exception as exc:
            # Covers a missing display in headless environments.
            print(f"GUI could not start ({exc}). Starting the terminal demo instead.")
            print()
            from game.cli import main as cli_main

            cli_main()
