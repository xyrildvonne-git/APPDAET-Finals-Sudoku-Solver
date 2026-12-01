"""Load, select, and reset Sudoku puzzle templates.

Built-in puzzles are read from data/puzzles.json.

NOTE: The JSON format is:
  {"id": 1, "name": "Puzzle 1", "board": [[...9 rows of 9 values...]]}

"""

import json
from pathlib import Path
from typing import Any

PROJECT_DIR = Path(__file__).resolve().parent
PUZZLE_FILE = PROJECT_DIR / "data" / "puzzles.json"


def validate_puzzle(board: list[list[int]]) -> tuple[bool, str]:
    """Check 9x9 dimensions, cell values, and contradictory given clues."""
    if not isinstance(board, list) or len(board) != 9:
        return False, "Puzzle must contain exactly 9 rows."

    for row_index, row in enumerate(board):
        if not isinstance(row, list) or len(row) != 9:
            return False, f"Row {row_index + 1} must contain exactly 9 cells."
        for col_index, value in enumerate(row):
            if isinstance(value, bool) or not isinstance(value, int) or value not in range(10):
                return False, (
                    f"Cell at row {row_index + 1}, column {col_index + 1} "
                    "must be an integer from 0 to 9."
                )

    # Check duplicate non-zero values in every row and column
    for index in range(9):
        row_values = [value for value in board[index] if value != 0]
        if len(row_values) != len(set(row_values)):
            return False, f"Contradictory clues in row {index + 1}."

        column_values = [board[row][index] for row in range(9) if board[row][index] != 0]
        if len(column_values) != len(set(column_values)):
            return False, f"Contradictory clues in column {index + 1}."

    # Check duplicate non-zero values in every 3x3 box.
    for box_row in range(0, 9, 3):
        for box_col in range(0, 9, 3):
            values = [
                board[row][col]
                for row in range(box_row, box_row + 3)
                for col in range(box_col, box_col + 3)
                if board[row][col] != 0
            ]
            if len(values) != len(set(values)):
                return False, (
                    f"Contradictory clues in 3x3 box starting at "
                    f"row {box_row + 1}, column {box_col + 1}."
                )

    return True, "Puzzle is valid."


def load_puzzles(file_path: str | Path = PUZZLE_FILE) -> list[dict[str, Any]]:
    """Load and validate puzzles.json"""
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Puzzle library not found: {file_path}. "
        )

    with file_path.open("r", encoding="utf-8") as file:
        puzzles = json.load(file)

    if not isinstance(puzzles, list):
        raise ValueError("puzzles.json must contain a JSON list of puzzles.")

    for index, puzzle in enumerate(puzzles, start=1):
        if not isinstance(puzzle, dict) or "board" not in puzzle:
            raise ValueError(f"Puzzle entry {index} must be an object with a 'board' field.")

        is_valid, message = validate_puzzle(puzzle["board"])
        if not is_valid:
            raise ValueError(f"Puzzle entry {index} is invalid: {message}")

        puzzle.setdefault("id", index)
        puzzle.setdefault("name", f"Puzzle {index}")

    return puzzles


def get_puzzle(puzzles: list[dict[str, Any]], puzzle_id: int) -> dict[str, Any]:
    """Return the puzzle with the given ID, with a fresh board copy."""
    for puzzle in puzzles:
        if puzzle.get("id") == puzzle_id:
            return {
                **puzzle,
                "board": copy_puzzle(puzzle["board"]),
            }
    raise KeyError(f"No puzzle found with ID {puzzle_id}.")


def copy_puzzle(board: list[list[int]]) -> list[list[int]]:
    """Return a deep copy of a 9x9 board"""
    return [row[:] for row in board]


def parse_puzzle_text(text: str) -> list[list[int]]:
    """Parse a puzzle written as 81 digits or as 9 rows

    NOTE: Zeros or dots represent empty cells. Whitespace and common separators are ignored.
    """
    if not isinstance(text, str):
        raise TypeError("Puzzle text must be a string.")

    cleaned = "".join(
        character for character in text
        if character.isdigit() or character == "."
    )

    if len(cleaned) != 81:
        raise ValueError(
            f"Puzzle text must contain exactly 81 cells; found {len(cleaned)}."
        )

    board = []

    for row_index in range(9):
        row_text = cleaned[row_index * 9:(row_index + 1) * 9]

        row = [
            0 if character == "." else int(character)
            for character in row_text
        ]

        board.append(row)

    is_valid, message = validate_puzzle(board)

    if not is_valid:
        raise ValueError(message)

    return board