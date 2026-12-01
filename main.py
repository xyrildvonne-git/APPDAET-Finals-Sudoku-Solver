"""Application entry point for the Sudoku Solver."""

from puzzle_manager import load_puzzles, get_puzzle
from validator import has_contradictory_clues, is_complete_and_valid
from solver import solve_sudoku


def display_board(board):
    """Display a Sudoku board in the terminal."""
    for row in board:
        print(" ".join(str(number) if number != 0 else "." for number in row))


def main():
    """Load, validate, and solve a selected Sudoku puzzle."""

    puzzles = load_puzzles()

    if not puzzles:
        print("No puzzles available.")
        return

    print("Available Sudoku Puzzles:")
    for puzzle in puzzles:
        print(f"{puzzle['id']}: {puzzle['name']}")

    try:
        puzzle_id = int(input("\nEnter puzzle ID: "))
    except ValueError:
        print("Invalid input. Please enter a number.")
        return

    try:
        selected_puzzle = get_puzzle(puzzles, puzzle_id)
    except KeyError:
        print("Puzzle not found.")
        return

    board = selected_puzzle["board"]

    print(f"\nSelected: {selected_puzzle['name']}")
    print("\nOriginal Puzzle:")
    display_board(board)

    if has_contradictory_clues(board):
        print("\nInvalid puzzle: contradictory clues detected.")
        return

    print("\nSolving puzzle...")

    if solve_sudoku(board):
        if is_complete_and_valid(board):
            print("\nSolved Sudoku:")
            display_board(board)
            print("\nPuzzle solved successfully!")
        else:
            print("\nThe resulting board is not valid.")
    else:
        print("\nNo solution exists for this puzzle.")


if __name__ == "__main__":
    main()