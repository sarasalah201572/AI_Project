from ai.move_generator import ordered_moves


def empty_board(n=10):
    return [[0] * n for _ in range(n)]


def test_ordered_moves_puts_winning_move_first():
    board = empty_board()
    board[5][2:7] = [2] * 5  # AI can win immediately
    board[2][2:7] = [1] * 5  # opponent also has a threat

    moves = ordered_moves(board, 2)

    assert moves[0] in [(5, 1), (5, 7)]


def test_ordered_moves_puts_blocking_move_first():
    board = empty_board()
    board[5][2:7] = [1] * 5  # opponent can win immediately

    moves = ordered_moves(board, 2)

    assert moves[0] in [(5, 1), (5, 7)]
