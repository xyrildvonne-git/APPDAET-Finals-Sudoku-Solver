BOARD_SIZE = 9
BOX_SIZE = 3
EMPTY_CELL = 0


def is_valid_placement(board, row, col, number):
    """Check whether a number can be placed in a cell."""

    if not (0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE):
        return False

    if not (1 <= number <= 9):
        return False

    for c in range(BOARD_SIZE):
        if c != col and board[row][c] == number:
            return False

    for r in range(BOARD_SIZE):
        if r != row and board[r][col] == number:
            return False

    start_row = (row // BOX_SIZE) * BOX_SIZE
    start_col = (col // BOX_SIZE) * BOX_SIZE

    for r in range(start_row, start_row + BOX_SIZE):
        for c in range(start_col, start_col + BOX_SIZE):
            if (r, c) != (row, col) and board[r][c] == number:
                return False

    return True


def has_contradictory_clues(board):
    """Detect duplicate or invalid starting clues."""

    if len(board) != 9 or any(len(row) != 9 for row in board):
        return True

    for row in range(9):
        for col in range(9):
            number = board[row][col]

            if number == EMPTY_CELL:
                continue

            if not isinstance(number, int) or not (1 <= number <= 9):
                return True

            if not is_valid_placement(board, row, col, number):
                return True

    return False


def is_complete_and_valid(board):
    """Check whether the board is complete and valid."""

    if has_contradictory_clues(board):
        return False

    for row in board:
        if EMPTY_CELL in row:
            return False

    return True