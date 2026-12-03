import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path

from solver import solve_sudoku
from validator import has_contradictory_clues
from puzzle_manager import load_puzzles, parse_puzzle_text, copy_puzzle


class SudokuGUI:

    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku Solver")
        self.root.geometry("600x750")
        self.root.resizable(False, False)

        # Load the built-in puzzle library
        try:
            self.puzzles = load_puzzles()
        except (FileNotFoundError, ValueError) as error:
            messagebox.showerror("Puzzle Library Error", str(error))
            self.root.destroy()
            return

        # Store available puzzles for the dropdown
        self.puzzle_options = {}

        for puzzle in self.puzzles:
            self.puzzle_options[puzzle["name"]] = copy_puzzle(
                puzzle["board"]
            )

        # Keep track of the original selected puzzle
        self.original_board = None
        self.current_puzzle_name = ""

        # Animation state
        self.animation_steps = []
        self.animation_index = 0
        self.animation_job = None
        self.active_cell = None
        self.animation_delay = 80  # milliseconds between visible actions

        # Store Sudoku Entry widgets
        self.entries = [
            [None for _ in range(9)]
            for _ in range(9)
        ]

        self.create_widgets()

        # Load the first available puzzle
        if self.puzzles:
            first_puzzle = self.puzzles[0]["name"]
            self.puzzle_selector.set(first_puzzle)
            self.select_puzzle()

    def create_widgets(self):

        # Application title
        title = tk.Label(
            self.root,
            text="SUDOKU SOLVER",
            font=("Arial", 24, "bold")
        )
        title.pack(pady=(20, 5))

        subtitle = tk.Label(
            self.root,
            text="Select a puzzle, enter your own, or let the solver solve it.",
            font=("Arial", 10)
        )
        subtitle.pack(pady=(0, 15))

        # Puzzle selection section
        selection_frame = tk.Frame(self.root)
        selection_frame.pack(pady=10)

        tk.Label(
            selection_frame,
            text="Select Puzzle:",
            font=("Arial", 11, "bold")
        ).grid(row=0, column=0, padx=5)

        self.puzzle_selector = ttk.Combobox(
            selection_frame,
            values=list(self.puzzle_options.keys()),
            state="readonly",
            width=22,
            font=("Arial", 10)
        )
        self.puzzle_selector.grid(row=0, column=1, padx=5)

        self.puzzle_selector.bind(
            "<<ComboboxSelected>>",
            self.select_puzzle
        )

        # Upload puzzle button
        upload_button = tk.Button(
            selection_frame,
            text="Upload Puzzle",
            font=("Arial", 10, "bold"),
            command=self.upload_puzzle
        )
        upload_button.grid(row=0, column=2, padx=5)

        # Sudoku board container
        self.board_frame = tk.Frame(self.root)
        self.board_frame.pack(pady=20)

        # Create nine 3x3 boxes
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

                # Create nine cells inside each box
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

        # Main action buttons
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

        # Animation speed control (lower milliseconds = faster animation)
        speed_frame = tk.Frame(self.root)
        speed_frame.pack(pady=(0, 8))

        tk.Label(
            speed_frame,
            text="Animation delay (ms):",
            font=("Arial", 9)
        ).pack(side="left", padx=5)

        self.speed_scale = tk.Scale(
            speed_frame,
            from_=20,
            to=500,
            orient="horizontal",
            length=220,
            resolution=10,
            command=self.change_animation_speed
        )
        self.speed_scale.set(self.animation_delay)
        self.speed_scale.pack(side="left")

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

        # Upload instructions
        instructions = tk.Label(
            self.root,
            text="Upload format: 81 digits or 9 rows of 9 digits.\n"
                 "Use 0 or . for empty cells.",
            font=("Arial", 9),
            fg="gray"
        )
        instructions.pack(pady=10)

    def change_animation_speed(self, value):
        """Update the delay between displayed solver actions."""
        self.animation_delay = int(float(value))

    def validate_cell_input(self, value):
        """Allow only one digit from 1 to 9, or an empty cell."""

        if value == "":
            return True

        return len(value) == 1 and value in "123456789"

    def load_puzzle(self, board):
        """Display a Sudoku puzzle on the GUI."""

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

    def select_puzzle(self, event=None):
        """Load the puzzle selected from the dropdown."""

        self.stop_animation()
        puzzle_name = self.puzzle_selector.get()

        if puzzle_name not in self.puzzle_options:
            return

        board = self.puzzle_options[puzzle_name]

        self.current_puzzle_name = puzzle_name
        self.original_board = copy_puzzle(board)

        self.load_puzzle(self.original_board)

        self.status_label.config(
            text=f"Status: Loaded {puzzle_name}",
            fg="green"
        )

    def upload_puzzle(self):
        """Allow the user to upload a Sudoku puzzle from a text file."""

        self.stop_animation()
        file_path = filedialog.askopenfilename(
            title="Upload Sudoku Puzzle",
            filetypes=[
                ("Text Files", "*.txt"),
                ("Sudoku Files", "*.sdk"),
                ("All Files", "*.*")
            ]
        )

        if not file_path:
            return

        try:
            # Read the uploaded file
            with open(file_path, "r", encoding="utf-8") as file:
                puzzle_text = file.read()

            # Convert the text into a 9x9 Sudoku board
            board = parse_puzzle_text(puzzle_text)

            # Create a name for the uploaded puzzle
            puzzle_name = f"Uploaded: {Path(file_path).name}"

            # Add the uploaded puzzle to the available options
            self.puzzle_options[puzzle_name] = copy_puzzle(board)

            self.puzzle_selector["values"] = list(
                self.puzzle_options.keys()
            )

            # Automatically select the uploaded puzzle
            self.puzzle_selector.set(puzzle_name)

            self.current_puzzle_name = puzzle_name
            self.original_board = copy_puzzle(board)

            self.load_puzzle(self.original_board)

            self.status_label.config(
                text="Status: Custom puzzle uploaded successfully!",
                fg="green"
            )

            messagebox.showinfo(
                "Upload Successful",
                "Your Sudoku puzzle has been uploaded successfully!"
            )

        except (OSError, UnicodeError, ValueError, TypeError) as error:

            messagebox.showerror(
                "Upload Error",
                f"Unable to upload puzzle:\n\n{error}"
            )

    def solve_puzzle(self):
        """Record the solver actions, then animate them on the board."""

        # Prevent starting a second animation while one is already running
        if self.animation_job is not None:
            return

        board = self.get_board()

        # Check for contradictory clues before running the solver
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

        # Solve a copy so the original board remains available for Reset
        solved_board = copy_puzzle(board)
        self.animation_steps = []

        if not solve_sudoku(solved_board, self.animation_steps):
            self.status_label.config(
                text="Status: No solution exists!",
                fg="red"
            )
            messagebox.showerror(
                "No Solution",
                "The Sudoku puzzle cannot be solved."
            )
            return

        # Start from the original puzzle and replay the recorded actions
        self.load_puzzle(board)
        self.animation_index = 0
        self.active_cell = None
        self.status_label.config(
            text=f"Status: Solving... 0/{len(self.animation_steps)} actions",
            fg="blue"
        )
        self.play_next_step()

    def play_next_step(self):
        """Display one recorded solver action, then schedule the next one"""

        if self.animation_index >= len(self.animation_steps):
            self.animation_job = None
            self.finish_animation()
            return

        step = self.animation_steps[self.animation_index]
        row = step["row"]
        col = step["col"]
        entry = self.entries[row][col]
        action = step["action"]

        # Remove the previous cell highlight.
        if self.active_cell is not None:
            old_row, old_col = self.active_cell
            old_entry = self.entries[old_row][old_col]
            if self.original_board[old_row][old_col] == 0:
                old_entry.config(
                    readonlybackground="#e2f5e9" if old_entry.get() else "white",
                    bg="white"
                )

        if action == "select":
            self.active_cell = (row, col)
            entry.config(state="normal", bg="#fff2a8")
            self.status_label.config(
                text=(
                    f"Status: Checking row {row + 1}, column {col + 1} "
                    f"(step {self.animation_index + 1}/{len(self.animation_steps)})"
                ),
                fg="blue"
            )

        elif action == "place":
            entry.config(state="normal")
            entry.delete(0, tk.END)
            entry.insert(0, str(step["number"]))
            entry.config(
                state="readonly",
                readonlybackground="#e2f5e9",
                fg="#187a3b"
            )
            self.active_cell = None
            self.status_label.config(
                text=(
                    f"Status: Placed {step['number']} at row {row + 1}, "
                    f"column {col + 1} "
                    f"(step {self.animation_index + 1}/{len(self.animation_steps)})"
                ),
                fg="green"
            )

        elif action == "backtrack":
            entry.config(state="normal")
            entry.delete(0, tk.END)
            entry.config(bg="white", fg="black")
            self.active_cell = None
            self.status_label.config(
                text=(
                    f"Status: Backtracking at row {row + 1}, "
                    f"column {col + 1} - removing {step['number']} "
                    f"(step {self.animation_index + 1}/{len(self.animation_steps)})"
                ),
                fg="red"
            )

        self.animation_index += 1
        self.animation_job = self.root.after(
            self.animation_delay,
            self.play_next_step
        )

    def finish_animation(self):
        """Apply final cell styling after all recorded actions are displayed"""

        for row in range(9):
            for col in range(9):
                entry = self.entries[row][col]
                entry.config(state="normal")

                if self.original_board[row][col] == 0:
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

    def stop_animation(self):
        """Cancel any scheduled animation before changing or resetting a puzzle"""

        if self.animation_job is not None:
            self.root.after_cancel(self.animation_job)
            self.animation_job = None

        self.animation_steps = []
        self.animation_index = 0
        self.active_cell = None

    def reset_puzzle(self):
        """Restore the currently selected or uploaded puzzle"""

        self.stop_animation()

        if self.original_board is None:
            return

        self.load_puzzle(self.original_board)

        self.status_label.config(
            text="Status: Puzzle reset.",
            fg="green"
        )


def main():
    """Launch the Sudoku Solver application."""

    root = tk.Tk()
    SudokuGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

