from .board import Board
from .constants import BLACK, DEFAULT_BOARD_SIZE, EMPTY, WHITE
from .rules import check_win

class GameState:
    def __init__(self, n=DEFAULT_BOARD_SIZE):
        self.board = Board(n)
        self.current_player = BLACK
        self.stones_left = 1
        self.winner = None
        self.history = []
#treat them like a variable 
    @property
    def n(self):
        return self.board.n

    @property
    def size(self):
        return self.board.n

    @property
    def game_over(self):
        return self.is_over()

    @property
    def last_move(self):
        if not self.history:
            return None
        return (self.history[-1][0], self.history[-1][1])

    def is_over(self):
        return self.winner is not None or self.board.is_full()
#return all the empty places
    def legal_moves(self):
        n = self.board.n
        return [
            (r, c)
            for r in range(n)
            for c in range(n)
            if self.board.grid[r][c] == EMPTY
        ]

    def get_candidate_moves(self, radius=2):
        if isinstance(radius, bool) or not isinstance(radius, int) or radius < 0:
            raise ValueError("radius must be a non-negative integer")

        n = self.board.n

        if self.board.stone_count == 0:
            return [(n // 2, n // 2)]

        grid = self.board.grid
        candidates = set()

        for r in range(n):
            for c in range(n):
                if grid[r][c] == EMPTY:
                    continue

                row_start = max(0, r - radius)
                row_end = min(n, r + radius + 1)
                col_start = max(0, c - radius)
                col_end = min(n, c + radius + 1)

                for rr in range(row_start, row_end):
                    for cc in range(col_start, col_end):
                        if grid[rr][cc] == EMPTY:
                            candidates.add((rr, cc))

        return sorted(candidates)

    def play(self, r, c):
        if self.is_over():
            raise ValueError("Game is already over")

        if not self.board.is_inside(r, c):
            raise ValueError(f"Move ({r}, {c}) is outside the board")

        if not self.board.is_empty(r, c):
            raise ValueError(f"Cell ({r}, {c}) is already occupied")

        player = self.current_player
        snapshot = (r, c, player, self.stones_left, self.winner)

        self.board.place(r, c, player)
        self.history.append(snapshot)

        if check_win(self.board, r, c, player):
            self.winner = player
            return

        self.stones_left -= 1

        if self.stones_left == 0:
            self.current_player = WHITE if player == BLACK else BLACK
            self.stones_left = 2

    def undo(self):
        if not self.history:
            raise IndexError("No moves to undo")

        r, c, player, stones_left, winner = self.history.pop()
        self.board.remove(r, c)
        self.current_player = player
        self.stones_left = stones_left
        self.winner = winner

    def play_move(self, r, c, player=None):
        if player is not None and player != self.current_player:
            return False

        try:
            self.play(r, c)
        except ValueError:
            return False

        return True

    def copy(self):
        clone = GameState.__new__(GameState)
        clone.board = self.board.copy()
        clone.current_player = self.current_player
        clone.stones_left = self.stones_left
        clone.winner = self.winner
        clone.history = list(self.history)
        return clone

    def __str__(self):
        return str(self.board)

    def __repr__(self):
        return (
            f"GameState(n={self.n}, current_player={self.current_player}, "
            f"stones_left={self.stones_left}, winner={self.winner})"
        )