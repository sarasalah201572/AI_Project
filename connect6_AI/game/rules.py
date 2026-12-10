from .constants import BLACK, DIRECTIONS, WHITE, WIN_LENGTH


def _grid(board):
    return board.grid if hasattr(board, "grid") else board


def _size(board):
    return board.n if hasattr(board, "n") else len(_grid(board))


def find_winning_line(board, r, c, player, target=WIN_LENGTH):
    if player not in (BLACK, WHITE) or target < 1:
        return None

    grid = _grid(board)
    n = _size(board)

    if not (isinstance(r, int) and isinstance(c, int)):
        return None

    if not (0 <= r < n and 0 <= c < n):
        return None

    if grid[r][c] != player:
        return None

    for dr, dc in DIRECTIONS:
        line = [(r, c)]

        for sign in (1, -1):
            rr = r + dr * sign
            cc = c + dc * sign

            while 0 <= rr < n and 0 <= cc < n and grid[rr][cc] == player:
                line.append((rr, cc))
                rr += dr * sign
                cc += dc * sign

        if len(line) >= target:
            line.sort(key=lambda cell: cell[0] * dr + cell[1] * dc)
            return line

    return None


def check_win(board, r, c, player, target=WIN_LENGTH):
    return find_winning_line(board, r, c, player, target=target) is not None