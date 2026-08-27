import random

from flask import Flask, render_template, jsonify, request, session

import sudoku_logic
from state import get_current_game, set_current_game

app = Flask(__name__)
app.config['SECRET_KEY'] = 'sudoku-development-key'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/new')
def new_game():
    difficulty = request.args.get('difficulty')
    clues = request.args.get('clues')

    try:
        if difficulty is not None:
            puzzle, solution = sudoku_logic.generate_puzzle(difficulty=difficulty)
        else:
            puzzle, solution = sudoku_logic.generate_puzzle(clues=clues if clues is not None else 35)
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400

    set_current_game(puzzle, solution)
    return jsonify({'puzzle': puzzle})


@app.route('/hint', methods=['POST'])
def give_hint():
    data = request.get_json(silent=True)
    board = data.get('board') if isinstance(data, dict) else None
    game = get_current_game()
    solution = game.get('solution')

    if solution is None:
        return jsonify({'error': 'No game in progress'}), 400

    if (
        not isinstance(board, list)
        or len(board) != sudoku_logic.SIZE
        or any(
            not isinstance(row, list)
            or len(row) != sudoku_logic.SIZE
            or any(not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= sudoku_logic.SIZE for value in row)
            for row in board
        )
    ):
        return jsonify({'error': 'Board must be a 9x9 grid containing integers from 0 to 9'}), 400

    empty_cells = [
        (row, col)
        for row in range(sudoku_logic.SIZE)
        for col in range(sudoku_logic.SIZE)
        if board[row][col] == 0 and game['original_puzzle'][row][col] == sudoku_logic.EMPTY
    ]

    if not empty_cells:
        return jsonify({'error': 'No empty cells left'}), 400

    row, col = random.choice(empty_cells)
    value = solution[row][col]
    game['hints_used'] = game.get('hints_used', 0) + 1
    session['game'] = game

    return jsonify({
        'row': row,
        'col': col,
        'value': value,
        'hints_used': game['hints_used'],
    })

@app.route('/check', methods=['POST'])
def check_solution():
    data = request.get_json(silent=True)
    board = data.get('board') if isinstance(data, dict) else None
    game = get_current_game()
    solution = game.get('solution')
    if solution is None:
        return jsonify({'error': 'No game in progress'}), 400

    if (
        not isinstance(board, list)
        or len(board) != sudoku_logic.SIZE
        or any(
            not isinstance(row, list)
            or len(row) != sudoku_logic.SIZE
            or any(not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= sudoku_logic.SIZE for value in row)
            for row in board
        )
    ):
        return jsonify({'error': 'Board must be a 9x9 grid containing integers from 0 to 9'}), 400

    incorrect = []
    for i in range(sudoku_logic.SIZE):
        for j in range(sudoku_logic.SIZE):
            if game['original_puzzle'][i][j] != sudoku_logic.EMPTY:
                continue
            if board[i][j] != solution[i][j]:
                incorrect.append([i, j])
    return jsonify({'incorrect': incorrect})

if __name__ == '__main__':
    app.run(debug=True)