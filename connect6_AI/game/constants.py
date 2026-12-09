# Constants used in the game.
# Board positions are written as (row, column), starting from (0, 0) at the top-left.

EMPTY = 0
BLACK = 1
WHITE = 2

# Number of stones needed to win
WIN_LENGTH = 6

# Minimum and maximum board sizes
MIN_BOARD_SIZE = WIN_LENGTH
MAX_BOARD_SIZE = 30

# Default board size
DEFAULT_BOARD_SIZE = 19

# Directions used to check for a winning line
# (horizontal, vertical, and both diagonals)
DIRECTIONS = [
    (0, 1),
    (1, 0),
    (1, 1),
    (1, -1),
]

# Player names
PLAYER_NAMES = {
    BLACK: "Black",
    WHITE: "White",
}

# Symbols used to represent the board cells
SYMBOLS = {
    EMPTY: ".",
    BLACK: "X",
    WHITE: "O",
}
