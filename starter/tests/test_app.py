"""Integration tests for app.py - tests the Flask application routes."""
import json
import pytest
import copy


class TestIndexRoute:
    """Tests for the index route."""
    
    def test_index_returns_200(self, client):
        """Verify GET / returns a 200 status code."""
        response = client.get('/')
        assert response.status_code == 200, "Index route should return 200 OK"
    
    def test_index_returns_html(self, client):
        """Verify GET / returns HTML content."""
        response = client.get('/')
        assert response.content_type.startswith('text/html'), "Index should return HTML content"


class TestNewGameRoute:
    """Tests for the /new route that generates new puzzles."""
    
    def test_new_game_returns_200(self, client):
        """Verify GET /new returns a 200 status code."""
        response = client.get('/new')
        assert response.status_code == 200, "/new route should return 200 OK"
    
    def test_new_game_returns_json(self, client):
        """Verify GET /new returns JSON response."""
        response = client.get('/new')
        assert response.content_type == 'application/json', "/new should return JSON"
    
    def test_new_game_returns_puzzle(self, client):
        """Verify GET /new returns a puzzle in the response."""
        response = client.get('/new')
        data = response.get_json()
        assert 'puzzle' in data, "Response should contain 'puzzle' key"
        puzzle = data['puzzle']
        assert puzzle is not None, "Puzzle should not be None"
    
    def test_new_game_puzzle_dimensions(self, client):
        """Verify returned puzzle is a 9x9 grid."""
        response = client.get('/new')
        puzzle = response.get_json()['puzzle']
        assert len(puzzle) == 9, "Puzzle should have 9 rows"
        assert all(len(row) == 9 for row in puzzle), "Each row should have 9 columns"
    
    def test_new_game_default_clues(self, client):
        """Verify default puzzle has 35 clues."""
        response = client.get('/new')
        puzzle = response.get_json()['puzzle']
        clue_count = sum(1 for row in puzzle for cell in row if cell != 0)
        assert clue_count == 35, "Default puzzle should have 35 clues"

    def test_new_game_difficulty_levels(self, client):
        """Verify the /new route supports easy, medium, and hard difficulties."""
        expected = {
            'easy': 45,
            'medium': 35,
            'hard': 25,
        }

        for difficulty, clues in expected.items():
            response = client.get(f'/new?difficulty={difficulty}')
            assert response.status_code == 200, f"Difficulty {difficulty} should return 200"
            puzzle = response.get_json()['puzzle']
            actual_clues = sum(1 for row in puzzle for cell in row if cell != 0)
            assert abs(actual_clues - clues) <= 3, (
                f"Difficulty {difficulty} should have about {clues} clues, got {actual_clues}"
            )

    def test_new_game_invalid_difficulty(self, client):
        """Verify invalid difficulty values are rejected on the Flask side."""
        response = client.get('/new?difficulty=insane')
        assert response.status_code == 400, "Invalid difficulty should return 400"
        data = response.get_json()
        assert 'error' in data, "Invalid difficulty response should include an error message"

    def test_new_game_custom_clues(self, client):
        """Verify /new respects custom clue parameter (approximately)."""
        for clues in [20, 30, 40, 50]:
            response = client.get(f'/new?clues={clues}')
            puzzle = response.get_json()['puzzle']
            actual_clues = sum(1 for row in puzzle for cell in row if cell != 0)
            # With uniqueness verification, may reach slightly fewer clues
            # Require at least 85% of target clues to account for uniqueness constraints
            min_clues = int(clues * 0.85)  # Allow 15% variance
            assert actual_clues >= min_clues, \
                f"Puzzle with target {clues} should have at least {min_clues} clues, got {actual_clues}"
    
    def test_new_game_stores_puzzle_in_current(self, client, app):
        """Verify /new stores puzzle and solution in the session."""
        response = client.get('/new')
        assert response.status_code == 200

        with client.session_transaction() as flask_session:
            game = flask_session['game']
            assert game['puzzle'] is not None, "Puzzle should be stored in the session"
            assert game['solution'] is not None, "Solution should be stored in the session"
    
    def test_new_game_puzzle_matches_solution(self, client, app):
        """Verify puzzle clues match the solution."""
        response = client.get('/new')
        puzzle = response.get_json()['puzzle']
        
        with client.session_transaction() as flask_session:
            solution = flask_session['game']['solution']
        
        for i in range(9):
            for j in range(9):
                if puzzle[i][j] != 0:
                    assert puzzle[i][j] == solution[i][j], \
                        f"Puzzle clue at ({i},{j}) should match solution"


class TestCheckSolutionRoute:
    """Tests for the /check route that validates solutions."""
    
    def test_check_requires_post(self, client):
        """Verify /check only accepts POST requests."""
        response = client.get('/check')
        assert response.status_code in [405, 404], "GET /check should not be allowed"
    
    def test_check_returns_json(self, client, app):
        """Verify POST /check returns JSON response."""
        # Generate a new game first
        client.get('/new')
        
        with client.session_transaction() as flask_session:
            solution = flask_session['game']['solution']
        
        response = client.post('/check', 
                              data=json.dumps({'board': solution}),
                              content_type='application/json')
        assert response.content_type == 'application/json', "/check should return JSON"
    
    def test_check_correct_solution_no_incorrect_cells(self, client, app):
        """Verify checking the correct solution returns empty incorrect list."""
        # Generate a new game first
        client.get('/new')
        
        with client.session_transaction() as flask_session:
            solution = flask_session['game']['solution']
        
        response = client.post('/check',
                              data=json.dumps({'board': solution}),
                              content_type='application/json')
        data = response.get_json()
        assert 'incorrect' in data, "Response should contain 'incorrect' key"
        assert data['incorrect'] == [], "Correct solution should have no incorrect cells"
    
    def test_check_identifies_incorrect_cells(self, client, app):
        """Verify /check identifies cells that don't match solution."""
        # Generate a new game first
        client.get('/new')
        
        with client.session_transaction() as flask_session:
            game = flask_session['game']
            solution = game['solution']
            original_puzzle = game['original_puzzle']
        editable_cell = next(
            (row, col)
            for row in range(9)
            for col in range(9)
            if original_puzzle[row][col] == 0
        )
        board = copy.deepcopy(solution)
        
        row, col = editable_cell
        board[row][col] = (board[row][col] % 9) + 1
        
        response = client.post('/check',
                              data=json.dumps({'board': board}),
                              content_type='application/json')
        data = response.get_json()
        incorrect = data['incorrect']
        assert len(incorrect) > 0, "Should identify at least one incorrect cell"
        assert list(editable_cell) in incorrect, "Modified editable cell should be marked incorrect"
    
    def test_check_identifies_multiple_incorrect_cells(self, client, app):
        """Verify /check identifies multiple incorrect cells."""
        # Generate a new game first
        client.get('/new')
        
        with client.session_transaction() as flask_session:
            game = flask_session['game']
            solution = game['solution']
            original_puzzle = game['original_puzzle']
        editable_cells = [
            (row, col)
            for row in range(9)
            for col in range(9)
            if original_puzzle[row][col] == 0
        ][:3]
        assert len(editable_cells) == 3, "Puzzle should have at least three editable cells"
        board = copy.deepcopy(solution)
        
        for row, col in editable_cells:
            board[row][col] = (board[row][col] % 9) + 1
        
        response = client.post('/check',
                              data=json.dumps({'board': board}),
                              content_type='application/json')
        data = response.get_json()
        incorrect = data['incorrect']
        assert len(incorrect) == 3, "Should identify exactly three incorrect cells"
        assert {tuple(cell) for cell in incorrect} == set(editable_cells)
    
    def test_check_without_game_in_progress(self, client, app):
        """Verify /check returns error when no game in progress."""
        with client.session_transaction() as flask_session:
            flask_session.clear()
        
        board = [[0] * 9 for _ in range(9)]
        response = client.post('/check',
                              data=json.dumps({'board': board}),
                              content_type='application/json')
        assert response.status_code == 400, "Should return 400 error when no game in progress"
        data = response.get_json()
        assert 'error' in data, "Error response should contain 'error' key"
    
    def test_check_partial_board_against_solution(self, client, app):
        """Verify /check can validate a board that's partially filled."""
        # Generate a new game
        client.get('/new')
        
        with client.session_transaction() as flask_session:
            game = flask_session['game']
            puzzle = game['puzzle']
            solution = game['solution']
        
        # Create a board with just the puzzle clues (unfilled cells as 0)
        board = copy.deepcopy(puzzle)
        
        response = client.post('/check',
                              data=json.dumps({'board': board}),
                              content_type='application/json')
        data = response.get_json()
        incorrect = data['incorrect']
        
        # All empty cells (0s) should be marked as incorrect since they don't match solution
        for i in range(9):
            for j in range(9):
                if puzzle[i][j] == 0:  # Empty cell
                    assert [i, j] in incorrect, f"Empty cell at ({i},{j}) should be marked incorrect"

    def test_check_only_flags_player_mistakes_not_prefilled_clues(self, client, app):
        """Verify /check flags only user-entered mistakes and ignores correct prefilled clues."""
        client.get('/new')

        with client.session_transaction() as flask_session:
            game = flask_session['game']
            solution = game['solution']
            original_puzzle = game['original_puzzle']
        editable_cell = next(
            (row, col)
            for row in range(9)
            for col in range(9)
            if original_puzzle[row][col] == 0
        )
        prefilled_cell = next(
            (row, col)
            for row in range(9)
            for col in range(9)
            if original_puzzle[row][col] != 0
        )
        board = copy.deepcopy(solution)

        editable_row, editable_col = editable_cell
        prefilled_row, prefilled_col = prefilled_cell
        board[editable_row][editable_col] = (board[editable_row][editable_col] % 9) + 1
        board[prefilled_row][prefilled_col] = (board[prefilled_row][prefilled_col] % 9) + 1

        response = client.post('/check',
                              data=json.dumps({'board': board}),
                              content_type='application/json')
        data = response.get_json()
        incorrect = data['incorrect']

        assert list(editable_cell) in incorrect, "The wrong player-entered value should be flagged"
        assert list(prefilled_cell) not in incorrect, "Modified prefilled clues should not be flagged"


class TestHintRoute:
    """Tests for the /hint route."""

    def test_hint_returns_one_cell_and_increments_hint_count(self, client):
        """Verify a hint fills one empty editable cell and counts the hint."""
        client.get('/new')

        with client.session_transaction() as flask_session:
            board = copy.deepcopy(flask_session['game']['puzzle'])
        response = client.post('/hint', json={'board': board})
        data = response.get_json()

        assert response.status_code == 200, "Hint request should return 200"
        assert 'row' in data and 'col' in data and 'value' in data, "Hint should include a cell and value"
        with client.session_transaction() as flask_session:
            game = flask_session['game']
            assert game['solution'][data['row']][data['col']] == data['value'], "Hint should return the correct solution value"
            assert game['puzzle'][data['row']][data['col']] == 0, "Hint should not modify the session puzzle"
            assert game['hints_used'] >= 1, "Hint count should increase after a hint is used"

    def test_hint_does_not_touch_prefilled_cells(self, client):
        """Verify hints never replace a prefilled clue."""
        client.get('/new')

        with client.session_transaction() as flask_session:
            original_puzzle = [row[:] for row in flask_session['game']['puzzle']]
        with client.session_transaction() as flask_session:
            board = copy.deepcopy(flask_session['game']['puzzle'])
        response = client.post('/hint', json={'board': board})
        data = response.get_json()

        assert response.status_code == 200, "Hint request should return 200"
        assert original_puzzle[data['row']][data['col']] == 0, "Hint must pick an empty cell"
        with client.session_transaction() as flask_session:
            assert flask_session['game']['solution'][data['row']][data['col']] == data['value'], "The chosen empty cell should use the correct solution value"

    def test_hint_handles_no_empty_cells_gracefully(self, client):
        """Verify a no-empty-cell state returns a clean error instead of crashing."""
        client.get('/new')

        with client.session_transaction() as flask_session:
            game = flask_session['game']
            board = copy.deepcopy(game['solution'])

        response = client.post('/hint', json={'board': board})
        data = response.get_json()

        assert response.status_code == 400, "No-empty-cell hint request should return 400"
        assert 'error' in data, "No-empty-cell hint should include an error message"

    def test_hint_never_selects_player_entered_cell(self, client):
        """Verify a hint selects only a cell still empty in the submitted board."""
        client.get('/new')

        with client.session_transaction() as flask_session:
            game = flask_session['game']
            board = copy.deepcopy(game['puzzle'])
            solution = game['solution']
            editable_cells = [
                (row, col)
                for row in range(9)
                for col in range(9)
                if game['original_puzzle'][row][col] == 0
            ]

        selected_empty_cell = editable_cells[0]
        for row, col in editable_cells[1:]:
            board[row][col] = solution[row][col]

        response = client.post('/hint', json={'board': board})
        data = response.get_json()

        assert response.status_code == 200
        assert (data['row'], data['col']) == selected_empty_cell
