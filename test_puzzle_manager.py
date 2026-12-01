
import unittest

from puzzle_manager import (
    load_puzzles,
    get_puzzle,
    copy_puzzle,
    parse_puzzle_text,
    validate_puzzle
)


class TestPuzzleManager(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Load the puzzle library once before running the tests
        cls.puzzles = load_puzzles()

        cls.sample = (
            "530070000"
            "600195000"
            "098000060"
            "800060003"
            "400803001"
            "700020006"
            "060000280"
            "000419005"
            "000080079"
        )

        cls.sample_board = parse_puzzle_text(cls.sample)

    def test_load_puzzles(self):
        """Check that at least 50 puzzles are loaded."""
        self.assertGreaterEqual(len(self.puzzles), 50)

    def test_select_puzzle(self):
        """Check that a puzzle can be selected by ID."""
        puzzle = get_puzzle(self.puzzles, 1)

        self.assertIsNotNone(puzzle)
        self.assertIn("board", puzzle)
        self.assertEqual(len(puzzle["board"]), 9)

        for row in puzzle["board"]:
            self.assertEqual(len(row), 9)

    def test_copy_puzzle(self):
        """Check that copying a board does not change the original."""
        original = copy_puzzle(self.sample_board)
        copied = copy_puzzle(original)

        self.assertEqual(copied, original)

        # Change the copied board
        copied[0][0] = 9

        # Original board should remain unchanged
        self.assertNotEqual(copied, original)
        self.assertEqual(original[0][0], 5)

    def test_parse_valid_puzzle(self):
        """Check that valid puzzle text becomes a 9x9 board."""
        board = parse_puzzle_text(self.sample)

        self.assertEqual(len(board), 9)

        for row in board:
            self.assertEqual(len(row), 9)

        self.assertEqual(board[0][0], 5)
        self.assertEqual(board[0][1], 3)

    def test_parse_invalid_length(self):
        """Check that puzzle text with the wrong length is rejected."""
        invalid_text = "12345"

        with self.assertRaises(ValueError):
            parse_puzzle_text(invalid_text)

    def test_detect_duplicate_in_row(self):
        """Check that duplicate numbers in a row are rejected."""
        board = copy_puzzle(self.sample_board)

        board[0][1] = 5

        is_valid, message = validate_puzzle(board)

        self.assertFalse(is_valid)

    def test_detect_duplicate_in_column(self):
        """Check that duplicate numbers in a column are rejected."""
        board = copy_puzzle(self.sample_board)

        board[1][0] = 5

        is_valid, message = validate_puzzle(board)

        self.assertFalse(is_valid)

    def test_detect_duplicate_in_box(self):
        """Check that duplicate numbers in a 3x3 box are rejected."""
        board = copy_puzzle(self.sample_board)

        board[1][1] = 5

        is_valid, message = validate_puzzle(board)

        self.assertFalse(is_valid)

    def test_reset_board_copy(self):
        """Check that a modified board can be restored from its original."""
        original_board = copy_puzzle(self.sample_board)
        current_board = copy_puzzle(original_board)

        # Simulate the player changing a cell
        current_board[0][0] = 9

        # Simulate reset
        current_board = copy_puzzle(original_board)

        self.assertEqual(current_board, original_board)


if __name__ == "__main__":
    unittest.main(verbosity=2)


