import tkinter as tk
from tkinter import messagebox

from solver import solve_sudoku
from validator import has_contradictory_clues


# Temporary sample puzzle
# 0 represents an empty cell.
SAMPLE_PUZZLE = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9]
]


class SudokuGUI:

    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku Solver")
        self.root.geometry("550x680")
        self.root.resizable(False, False)

        # Keep a copy of the original puzzle
        self.original_board = [row[:] for row in SAMPLE_PUZZLE]

        # Store the Entry widgets
        self.entries = [
            [None for _ in range(9)]
            for _ in range(9)
        ]

        self.create_widgets()
        self.load_puzzle(self.original_board)

    def create_widgets(self):

        # Application title
        title = tk.Label(
            self.root,
            text="SUDOKU SOLVER",
            font=("Arial", 22, "bold")
        )
        title.pack(pady=(20, 5))

        subtitle = tk.Label(
            self.root,
            text="Complete the puzzle or let the solver do it for you.",
            font=("Arial", 10)
        )
        subtitle.pack(pady=(0, 15))

        # Main Sudoku board container
        self.board_frame = tk.Frame(self.root)
        self.board_frame.pack(pady=10)

        # Create the nine 3x3 boxes
        for box_row in range(3):
            for box_col in range(3):

                box = tk.Frame(
                    self.board_frame,
                    bd=2,
                    relief="solid"
                )

                box.grid(
                    row=box_row,
                    column=box_col,
                    padx=1,
                    pady=1
                )

                # Create the nine cells inside each box
                for cell_row in range(3):
                    for cell_col in range(3):

                        row = box_row * 3 + cell_row
                        col = box_col * 3 + cell_col

                        entry = tk.Entry(
                            box,
                            width=3,
                            font=("Arial", 18, "bold"),
                            justify="center",
                            bd=1,
                            validate="key",
                            validatecommand=(
                                self.root.register(
                                    self.validate_cell_input
                                ),
                                "%P"
                            )
                        )

                        entry.grid(
                            row=cell_row,
                            column=cell_col,
                            padx=2,
                            pady=2,
                            ipady=5
                        )

                        self.entries[row][col] = entry

        # Button container
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=20)

        solve_button = tk.Button(
            button_frame,
            text="Solve",
            font=("Arial", 12, "bold"),
            width=12,
            command=self.solve_puzzle
        )
        solve_button.grid(row=0, column=0, padx=10)

        reset_button = tk.Button(
            button_frame,
            text="Reset",
            font=("Arial", 12, "bold"),
            width=12,
            command=self.reset_puzzle
        )
        reset_button.grid(row=0, column=1, padx=10)

        # Status message
        self.status_label = tk.Label(
            self.root,
            text="Status: Ready",
            font=("Arial", 11),
            fg="green"
        )
        self.status_label.pack(pady=10)

        # Color legend
        legend = tk.Label(
            self.root,
            text="Gray: Original clues     Green: Solved values",
            font=("Arial", 9)
        )
        legend.pack(pady=5)

    def validate_cell_input(self, value):
        """Allow only one digit from 1 to 9, or an empty cell."""

        if value == "":
            return True

        return len(value) == 1 and value in "123456789"

    def load_puzzle(self, board):
        """Display a puzzle on the GUI."""

        for row in range(9):
            for col in range(9):

                entry = self.entries[row][col]
                number = board[row][col]

                entry.config(state="normal")
                entry.delete(0, tk.END)

                if number != 0:
                    entry.insert(0, str(number))
                    entry.config(
                        state="readonly",
                        readonlybackground="#e8eef7",
                        fg="black"
                    )
                else:
                    entry.config(
                        state="normal",
                        bg="white",
                        fg="black"
                    )

    def get_board(self):
        """Read the GUI cells and convert them into a 2D list."""

        board = []

        for row in range(9):
            current_row = []

            for col in range(9):
                value = self.entries[row][col].get()

                if value == "":
                    current_row.append(0)
                else:
                    current_row.append(int(value))

            board.append(current_row)

        return board

    def solve_puzzle(self):
        """Validate and solve the current Sudoku puzzle."""

        board = self.get_board()

        # Check for contradictory clues
        if has_contradictory_clues(board):
            self.status_label.config(
                text="Status: Invalid Sudoku puzzle!",
                fg="red"
            )

            messagebox.showerror(
                "Invalid Puzzle",
                "There are duplicate or invalid numbers in the board."
            )
            return

        # Make a copy because the solver modifies the board
        solved_board = [row[:] for row in board]

        # Call the recursive backtracking solver
        if solve_sudoku(solved_board):

            # Display the solution
            for row in range(9):
                for col in range(9):

                    entry = self.entries[row][col]
                    entry.config(state="normal")

                    entry.delete(0, tk.END)
                    entry.insert(0, str(solved_board[row][col]))

                    if board[row][col] == 0:
                        entry.config(
                            state="readonly",
                            readonlybackground="#e2f5e9",
                            fg="#187a3b"
                        )
                    else:
                        entry.config(
                            state="readonly",
                            readonlybackground="#e8eef7",
                            fg="black"
                        )

            self.status_label.config(
                text="Status: Sudoku solved successfully!",
                fg="green"
            )

        else:
            self.status_label.config(
                text="Status: No solution exists!",
                fg="red"
            )

            messagebox.showerror(
                "No Solution",
                "The Sudoku puzzle cannot be solved."
            )

    def reset_puzzle(self):
        """Restore the original sample puzzle."""

        self.load_puzzle(self.original_board)

        self.status_label.config(
            text="Status: Puzzle reset.",
            fg="green"
        )


def main():
    root = tk.Tk()
    app = SudokuGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
