if __name__ == "__main__":
    try:
        from interface.game_screen import run_game
    except ImportError as error:
        print("Pygame GUI unavailable (" + str(error) + "). Starting the terminal demo instead.")
        print()
        from game.cli import main as run_game
         #النسخه النصيه منها
        run_game()
    else:
        try:
            #النسخه الاساسيه 
            run_game()
        except Exception as error:
            # for example no display available
            print("GUI could not start (" + str(error) + "). Starting the terminal demo instead.")
            print()
            from game.cli import main as cli_main

            cli_main()

