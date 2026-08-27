"""Session-scoped game state for the Sudoku Flask app."""

from flask import session


EMPTY_GAME = {
    'puzzle': None,
    'solution': None,
    'original_puzzle': None,
    'hints_used': 0,
}


def get_current_game():
    return session.get('game', EMPTY_GAME.copy())


def set_current_game(puzzle, solution):
    session['game'] = {
        'puzzle': puzzle,
        'solution': solution,
        'original_puzzle': [row[:] for row in puzzle],
        'hints_used': 0,
    }


def clear_current_game():
    session.pop('game', None)
