# Connect-6

## One-time installation (no virtualenv)

```bash
./install.sh
# or
make install
```

## Run the game

```bash
./run.sh
# or
make run
```

`main.py` starts the Pygame GUI and automatically falls back to the
terminal demo if Pygame or a display is unavailable. You can also run the
terminal game directly with `python -m game.cli`.

## Run the tests

```bash
python -m pytest -q
# or
make test
```

Set `PYTHON=python` if `python3` is not the interpreter you want to use.
