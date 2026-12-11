from .constants import BLACK, DEFAULT_BOARD_SIZE, EMPTY, SYMBOLS, WHITE, WIN_LENGTH
from .rules import check_win
from .validation import validate_board_size


class Board:
    def __init__(self, n=DEFAULT_BOARD_SIZE):
        self.n = validate_board_size(n)
        self.grid = [[EMPTY] * n for i in range(n)]
        self.stone_count = 0

    def is_inside(self, r, c):
        if not isinstance(r, int) or not isinstance(c, int):
            return False
        if r < 0 or r >= self.n or c < 0 or c >= self.n:
            return False
        return True

    def is_empty(self, r, c):
        if self.is_inside(r, c) and self.grid[r][c] == EMPTY:
            return True
        return False

    def is_full(self):
        return self.stone_count >= self.n * self.n

    def place(self, r, c, player):
        if player != BLACK and player != WHITE:
            raise ValueError(f"Invalid player: {player!r}")
        if not self.is_inside(r, c):
            raise ValueError(f"Move ({r}, {c}) is outside the board")
        if self.grid[r][c] != EMPTY:
            raise ValueError(f"Cell ({r}, {c}) is already occupied")

        self.grid[r][c] = player
        self.stone_count += 1

    def remove(self, r, c):
        if not self.is_inside(r, c):
            raise ValueError(f"Move ({r}, {c}) is outside the board")
        if self.grid[r][c] == EMPTY:
            raise ValueError(f"Cell ({r}, {c}) is already empty")

        player = self.grid[r][c]
        self.grid[r][c] = EMPTY
        self.stone_count -= 1
        return player

    def copy(self):
        new_board = Board.__new__(Board)
        new_board.n = self.n
        new_board.grid = []
        for row in self.grid:
            new_board.grid.append(row[:])
        new_board.stone_count = self.stone_count
        return new_board

    def __getitem__(self, index):
        return self.grid[index]

    def __len__(self):
        return self.n

    def __iter__(self):
        return iter(self.grid)

    def __str__(self):
        rows = []
        for row in self.grid:
            line = []
            for cell in row:
                line.append(SYMBOLS[cell])
            rows.append(" ".join(line))
        return "\n".join(rows)

    def __repr__(self):
        return f"Board(n={self.n}, stones={self.stone_count})"


def create_board(size=DEFAULT_BOARD_SIZE):
    return Board(size)


def display_board(board):
    if isinstance(board, Board):
        print(board)
        return

    rows = []
    for row in board:
        line = []
        for cell in row:
            line.append(SYMBOLS.get(cell, str(cell)))
        rows.append(" ".join(line))
    print("\n".join(rows))


def is_valid_move(board, row, col):
    if isinstance(board, Board):
        return board.is_inside(row, col) and board.is_empty(row, col)

    size = len(board)

    if not isinstance(row, int) or not isinstance(col, int):
        return False
    if row < 0 or row >= size or col < 0 or col >= size:
        return False
    if board[row][col] != EMPTY:
        return False

    return True


def make_move(board, row, col, player):
    if player != BLACK and player != WHITE:
        return False
    if not is_valid_move(board, row, col):
        return False

    if isinstance(board, Board):
        board.place(row, col, player)
    else:
        board[row][col] = player

    return True


def check_winner(board, row, col, player, target=WIN_LENGTH):
    return check_win(board, row, col, player, target=target)
