"""Web version of the Sudoku Solver (replaces main.py and gui.py)."""

from flask import Flask, render_template, request, jsonify

from solver import solve_sudoku
from validator import has_contradictory_clues
from puzzle_manager import load_puzzles, parse_puzzle_text, copy_puzzle

app = Flask(__name__)

# Load the puzzle library once, when the server starts
puzzles = load_puzzles()


@app.route("/")
def home():
    """Show the web page."""
    return render_template("index.html")


@app.route("/api/puzzles")
def get_puzzles():
    """Send the built-in puzzles to the browser."""
    return jsonify(puzzles)


@app.route("/api/parse", methods=["POST"])
def parse():
    """Turn uploaded puzzle text into a 9x9 board."""
    text = request.get_json()["text"]
    try:
        board = parse_puzzle_text(text)
    except (ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400
    return jsonify({"board": board})


@app.route("/api/solve", methods=["POST"])
def solve():
    """Solve the board and send back the recorded steps."""
    board = request.get_json()["board"]

    if has_contradictory_clues(board):
        return jsonify({"status": "invalid"})

    solved_board = copy_puzzle(board)
    steps = []

    if not solve_sudoku(solved_board, steps):
        return jsonify({"status": "no_solution"})

    return jsonify({"status": "solved", "steps": steps})


if __name__ == "__main__":
    app.run(debug=True)
