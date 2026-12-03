
"""Student-implemented Sudoku solver using recursive backtracking.

Required functions:
- find_empty_cell(board)
- find_best_empty_cell(board)
- solve_sudoku(board)

The solver uses the Minimum Remaining Values (MRV) heuristic
to select the next empty cell with the fewest valid candidates.
"""

# Sudoku board constants
BOARD_SIZE = 9
BOX_SIZE = 3
EMPTY_CELL = 0


def is_candidate_valid(board, row, col, num):
    """Check whether a number can be placed in a specific cell"""

    # Check row
    for c in range(BOARD_SIZE):
        if board[row][c] == num:
            return False

    # Check column
    for r in range(BOARD_SIZE):
        if board[r][col] == num:
            return False

    # Check 3x3 box
    box_start_row = (row // BOX_SIZE) * BOX_SIZE
    box_start_col = (col // BOX_SIZE) * BOX_SIZE

    for r in range(box_start_row, box_start_row + BOX_SIZE):
        for c in range(box_start_col, box_start_col + BOX_SIZE):
            if board[r][c] == num:
                return False

    return True


def find_empty_cell(board):
    """Find the next empty cell, scanning from top-left to bottom-right.

    Returns (row, col) if an empty cell is found, otherwise None.
    """

    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            if board[row][col] == EMPTY_CELL:
                return row, col

    return None


def find_best_empty_cell(board):
    """Find the empty cell with the fewest valid candidates (MRV).

    Returns (row, col, candidates) if an empty cell is found, otherwise None.
    """

    best_cell = None
    best_candidates = None

    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            if board[row][col] == EMPTY_CELL:
                candidates = [
                    num for num in range(1, BOARD_SIZE + 1)
                    if is_candidate_valid(board, row, col, num)
                ]

                if best_candidates is None or len(candidates) < len(best_candidates):
                    best_cell = (row, col)
                    best_candidates = candidates

                # Stop early if a cell has no valid candidates.
                if len(candidates) == 0:
                    return row, col, []

    if best_cell is None:
        return None

    return best_cell[0], best_cell[1], best_candidates


def solve_sudoku(board, steps=None):

    # Select the empty cell with the fewest valid candidates
    selected_cell = find_best_empty_cell(board)

    # No empty cells left, so the puzzle is solved
    if selected_cell is None:
        return True

    row, col, candidates = selected_cell

    # Record which cell the MRV heuristic selected
    if steps is not None:
        steps.append({
            "action": "select",
            "row": row,
            "col": col,
            "number": None,
            "candidates": candidates.copy(),
        })

    # No valid candidates: trigger backtracking
    if not candidates:
        return False

    # Try each valid candidate
    for num in candidates:
        # Place the number and record the placement
        board[row][col] = num
        if steps is not None:
            steps.append({
                "action": "place",
                "row": row,
                "col": col,
                "number": num,
            })

        # Recursively solve the remaining puzzle
        if solve_sudoku(board, steps):
            return True

        # Undo the placement if it leads to a dead end
        if steps is not None:
            steps.append({
                "action": "backtrack",
                "row": row,
                "col": col,
                "number": num,
            })
        board[row][col] = EMPTY_CELL

    return False
