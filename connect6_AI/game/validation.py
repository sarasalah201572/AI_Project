from .constants import MAX_BOARD_SIZE, MIN_BOARD_SIZE


def validate_board_size(n):
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"Board size must be an int, got {type(n).__name__}")

    if n < MIN_BOARD_SIZE or n > MAX_BOARD_SIZE:
        raise ValueError(
            f"Board size must be between {MIN_BOARD_SIZE} and "
            f"{MAX_BOARD_SIZE} (inclusive); got {n}"
        )

    return n
