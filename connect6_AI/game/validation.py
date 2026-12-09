"""Board-size validation shared by the game, CLI, GUI, and AI config."""

from .constants import MAX_BOARD_SIZE, MIN_BOARD_SIZE


def validate_board_size(n):
    """Validate a square board size and return it unchanged.

    ``TypeError`` is used for wrong types (including ``bool``) and
    ``ValueError`` for sizes outside the supported range.
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"Board size must be an int, got {type(n).__name__}")
    if n < MIN_BOARD_SIZE or n > MAX_BOARD_SIZE:
        raise ValueError(
            f"Board size must be between {MIN_BOARD_SIZE} and "
            f"{MAX_BOARD_SIZE} (inclusive); got {n}"
        )
    return n
