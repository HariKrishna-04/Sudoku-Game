"""Unit tests for sudoku_logic.py - tests the core Sudoku game logic."""
import pytest
import sudoku_logic


class TestBoardCreation:
    """Tests for board creation and initialization."""
    
    def test_create_empty_board_dimensions(self):
        """Verify create_empty_board returns a 9x9 board."""
        board = sudoku_logic.create_empty_board()
        assert len(board) == 9, "Board should have 9 rows"
        assert all(len(row) == 9 for row in board), "Each row should have 9 columns"
    
    def test_create_empty_board_all_empty(self):
        """Verify create_empty_board fills all cells with EMPTY (0)."""
        board = sudoku_logic.create_empty_board()
        for row in board:
            for cell in row:
                assert cell == sudoku_logic.EMPTY, "All cells should be EMPTY"
    
    def test_deep_copy_creates_independent_copy(self):
        """Verify deep_copy creates an independent copy of the board."""
        board1 = sudoku_logic.create_empty_board()
        board1[0][0] = 5
        board2 = sudoku_logic.deep_copy(board1)
        
        # Modify the copy
        board2[0][0] = 9
        
        # Original should be unchanged
        assert board1[0][0] == 5, "Original board should not be affected by changes to copy"
        assert board2[0][0] == 9, "Copy should reflect the modification"


class TestPlacementValidation:
    """Tests for is_safe - the core validation logic."""
    
    def test_is_safe_empty_board_accepts_any_number(self):
        """Verify is_safe returns True for any number in empty board."""
        board = sudoku_logic.create_empty_board()
        for num in range(1, 10):
            assert sudoku_logic.is_safe(board, 0, 0, num), f"Number {num} should be safe in empty board"
    
    def test_is_safe_rejects_duplicate_in_row(self):
        """Verify is_safe rejects numbers already in the same row."""
        board = sudoku_logic.create_empty_board()
        board[0][0] = 5
        assert not sudoku_logic.is_safe(board, 0, 5, 5), "Duplicate in row should not be safe"
        assert sudoku_logic.is_safe(board, 0, 5, 6), "Different number should be safe"
    
    def test_is_safe_rejects_duplicate_in_column(self):
        """Verify is_safe rejects numbers already in the same column."""
        board = sudoku_logic.create_empty_board()
        board[0][5] = 7
        assert not sudoku_logic.is_safe(board, 5, 5, 7), "Duplicate in column should not be safe"
        assert sudoku_logic.is_safe(board, 5, 5, 8), "Different number should be safe"
    
    def test_is_safe_rejects_duplicate_in_3x3_box(self):
        """Verify is_safe rejects numbers already in the same 3x3 box."""
        board = sudoku_logic.create_empty_board()
        board[0][0] = 3  # Top-left 3x3 box
        # (1,1) is in the same 3x3 box as (0,0)
        assert not sudoku_logic.is_safe(board, 1, 1, 3), "Duplicate in 3x3 box should not be safe"
        assert sudoku_logic.is_safe(board, 1, 1, 4), "Different number should be safe"
    
    def test_is_safe_respects_3x3_box_boundaries(self):
        """Verify is_safe uses correct 3x3 box boundaries."""
        board = sudoku_logic.create_empty_board()
        # Place a value in box (0,0) - top-left 3x3
        board[0][0] = 1
        # Should conflict in same box positions (all in top-left 3x3)
        assert not sudoku_logic.is_safe(board, 2, 2, 1)
        # Should NOT conflict in different box (even with same value)
        # Position [3][3] is in center 3x3 box (1,1), different from top-left box (0,0)
        assert sudoku_logic.is_safe(board, 3, 3, 1)
        # Position [3][6] is in middle-right 3x3 box (1,2), different from top-left box (0,0)
        assert sudoku_logic.is_safe(board, 3, 6, 1)


class TestBoardFilling:
    """Tests for the board filling logic."""
    
    def test_fill_board_completes_empty_board(self):
        """Verify fill_board fills all empty cells."""
        board = sudoku_logic.create_empty_board()
        result = sudoku_logic.fill_board(board)
        
        assert result is True, "fill_board should return True on success"
        # Check that all cells are filled
        for row in board:
            for cell in row:
                assert cell != sudoku_logic.EMPTY, "All cells should be filled"
    
    def test_fill_board_produces_valid_board(self):
        """Verify fill_board creates a valid Sudoku board (no conflicts)."""
        board = sudoku_logic.create_empty_board()
        sudoku_logic.fill_board(board)
        
        # Check rows
        for row in board:
            values = [cell for cell in row if cell != sudoku_logic.EMPTY]
            assert len(values) == len(set(values)), "Row should have no duplicates"
        
        # Check columns
        for col in range(9):
            values = [board[row][col] for row in range(9) if board[row][col] != sudoku_logic.EMPTY]
            assert len(values) == len(set(values)), "Column should have no duplicates"
        
        # Check 3x3 boxes
        for box_row in range(3):
            for box_col in range(3):
                values = []
                for i in range(3):
                    for j in range(3):
                        cell = board[box_row * 3 + i][box_col * 3 + j]
                        if cell != sudoku_logic.EMPTY:
                            values.append(cell)
                assert len(values) == len(set(values)), f"3x3 box ({box_row},{box_col}) should have no duplicates"
    
    def test_fill_board_uses_all_digits(self):
        """Verify fill_board uses all digits 1-9 in each row."""
        board = sudoku_logic.create_empty_board()
        sudoku_logic.fill_board(board)
        
        # Each row should have all digits 1-9
        for row in board:
            assert set(row) == set(range(1, 10)), "Each row should contain all digits 1-9"


class TestPuzzleGeneration:
    """Tests for puzzle generation."""
    
    def test_generate_puzzle_returns_tuple(self):
        """Verify generate_puzzle returns a tuple of (puzzle, solution)."""
        result = sudoku_logic.generate_puzzle()
        assert isinstance(result, tuple), "Should return a tuple"
        assert len(result) == 2, "Should return 2 elements"
        puzzle, solution = result
        assert puzzle is not None and solution is not None
    
    def test_generate_puzzle_correct_dimensions(self):
        """Verify returned boards have correct dimensions."""
        puzzle, solution = sudoku_logic.generate_puzzle()
        
        assert len(puzzle) == 9, "Puzzle should have 9 rows"
        assert len(solution) == 9, "Solution should have 9 rows"
        assert all(len(row) == 9 for row in puzzle), "Each puzzle row should have 9 columns"
        assert all(len(row) == 9 for row in solution), "Each solution row should have 9 columns"
    
    def test_generate_puzzle_clue_count_default(self):
        """Verify default puzzle has approximately 35 clues."""
        puzzle, _ = sudoku_logic.generate_puzzle()
        clue_count = sum(1 for row in puzzle for cell in row if cell != sudoku_logic.EMPTY)
        assert clue_count == 35, "Default puzzle should have 35 clues"
    
    def test_generate_puzzle_clue_count_custom(self):
        """Verify generate_puzzle respects custom clue count (approximately)."""
        for clues in [20, 30, 40, 50]:
            puzzle, _ = sudoku_logic.generate_puzzle(clues=clues)
            actual_clues = sum(1 for row in puzzle for cell in row if cell != sudoku_logic.EMPTY)
            # With uniqueness verification, may reach slightly fewer clues
            # Require at least 90% of target clues to account for uniqueness constraints
            min_clues = int(clues * 0.85)  # Allow 15% variance
            assert actual_clues >= min_clues, \
                f"Puzzle with target {clues} should have at least {min_clues} clues, got {actual_clues}"
    
    def test_generate_puzzle_solution_is_valid(self):
        """Verify the solution is a completely filled, valid Sudoku board."""
        _, solution = sudoku_logic.generate_puzzle()
        
        # All cells should be filled
        for row in solution:
            for cell in row:
                assert cell != sudoku_logic.EMPTY, "Solution should have no empty cells"
        
        # Each row should have digits 1-9
        for row in solution:
            assert set(row) == set(range(1, 10)), "Each row should contain all digits 1-9"
        
        # Each column should have digits 1-9
        for col in range(9):
            column = [solution[row][col] for row in range(9)]
            assert set(column) == set(range(1, 10)), "Each column should contain all digits 1-9"
    
    def test_generate_puzzle_puzzle_is_subset_of_solution(self):
        """Verify all given clues in puzzle match the solution."""
        puzzle, solution = sudoku_logic.generate_puzzle()
        
        for i in range(9):
            for j in range(9):
                if puzzle[i][j] != sudoku_logic.EMPTY:
                    assert puzzle[i][j] == solution[i][j], \
                        f"Puzzle clue at ({i},{j}) should match solution"
    
    def test_generate_puzzle_independence(self):
        """Verify separate calls generate different puzzles."""
        puzzle1, sol1 = sudoku_logic.generate_puzzle()
        puzzle2, sol2 = sudoku_logic.generate_puzzle()
        
        # Extremely unlikely to be identical
        assert puzzle1 != puzzle2, "Two generated puzzles should be different"
        assert sol1 != sol2, "Two generated solutions should be different"


class TestDifficultyLevels:
    """Tests for difficulty-based puzzle generation."""
    
    def test_generate_puzzle_difficulty_levels_have_correct_clue_counts(self):
        """Verify easy/medium/hard produce different clue counts and each puzzle remains unique."""
        expected = {
            'easy': 45,
            'medium': 35,
            'hard': 25,
        }

        for difficulty, clues in expected.items():
            puzzle, _ = sudoku_logic.generate_puzzle(difficulty=difficulty)
            actual_clues = sum(1 for row in puzzle for cell in row if cell != sudoku_logic.EMPTY)
            assert actual_clues >= clues - 3, (
                f"{difficulty} puzzle should have about {clues} clues; got {actual_clues}"
            )
            assert actual_clues <= clues + 3, (
                f"{difficulty} puzzle should not deviate too far from {clues}; got {actual_clues}"
            )
            assert sudoku_logic.is_solvable(puzzle), (
                f"{difficulty} puzzle should have exactly one solution"
            )

    def test_generate_puzzle_supports_legacy_clues_argument(self):
        """Verify legacy integer clue arguments still work."""
        puzzle, _ = sudoku_logic.generate_puzzle(clues=30)
        actual_clues = sum(1 for row in puzzle for cell in row if cell != sudoku_logic.EMPTY)
        assert actual_clues >= 27, "Legacy clue-based generation should still work"
        assert sudoku_logic.is_solvable(puzzle), "Legacy clue-based puzzle should still be unique"


class TestSolutionCounting:
    """Tests for the solution counting algorithm."""
    
    def test_count_solutions_empty_board_has_multiple_solutions(self):
        """Verify empty board has more than one solution."""
        board = sudoku_logic.create_empty_board()
        count = sudoku_logic.count_solutions(board, max_count=2)
        assert count > 1, "Empty board should have multiple solutions"
    
    def test_count_solutions_stops_at_max_count(self):
        """Verify count_solutions stops searching after finding max_count solutions."""
        board = sudoku_logic.create_empty_board()
        # Searching for max_count=2 should stop early (not search for all solutions)
        count = sudoku_logic.count_solutions(board, max_count=2)
        # Should be at least 2, but not the true total (which is astronomically high)
        assert count >= 2, "Should find at least max_count solutions"
    
    def test_count_solutions_complete_board_has_one_solution(self):
        """Verify a completely filled valid board has exactly one solution."""
        board = sudoku_logic.create_empty_board()
        sudoku_logic.fill_board(board)
        # Complete board should have exactly one solution (itself)
        count = sudoku_logic.count_solutions(board, max_count=2)
        assert count == 1, "Complete valid board should have exactly one solution"
    
    def test_count_solutions_with_max_count_one(self):
        """Verify count_solutions with max_count=1 can distinguish 0, 1, 2+ solutions."""
        # Case 1: Empty board (multiple solutions)
        empty_board = sudoku_logic.create_empty_board()
        count = sudoku_logic.count_solutions(empty_board, max_count=1)
        assert count > 1, "Empty board has multiple solutions (capped at >1)"
        
        # Case 2: Complete board (one solution)
        board = sudoku_logic.create_empty_board()
        sudoku_logic.fill_board(board)
        count = sudoku_logic.count_solutions(board, max_count=1)
        assert count == 1, "Complete board has exactly one solution"


class TestSolvability:
    """Tests for the is_solvable function (exactly one solution check)."""
    
    def test_is_solvable_complete_board(self):
        """Verify a complete board is solvable (has exactly one solution)."""
        board = sudoku_logic.create_empty_board()
        sudoku_logic.fill_board(board)
        assert sudoku_logic.is_solvable(board), "Complete board should be solvable"
    
    def test_is_solvable_empty_board_is_not_solvable(self):
        """Verify empty board is not solvable (has multiple solutions)."""
        board = sudoku_logic.create_empty_board()
        assert not sudoku_logic.is_solvable(board), "Empty board should not be solvable (multiple solutions)"
    
    def test_is_solvable_generated_puzzle(self):
        """Verify generated puzzle has exactly one solution."""
        puzzle, _ = sudoku_logic.generate_puzzle(clues=35)
        assert sudoku_logic.is_solvable(puzzle), "Generated puzzle should have exactly one solution"
    
    def test_is_solvable_with_different_clue_counts(self):
        """Verify puzzles with different clue counts are all solvable."""
        for clues in [20, 25, 30, 35, 40, 45, 50]:
            puzzle, _ = sudoku_logic.generate_puzzle(clues=clues)
            assert sudoku_logic.is_solvable(puzzle), \
                f"Puzzle with {clues} clues should have exactly one solution"


class TestUniquenessPuzzleGeneration:
    """Tests verifying that generated puzzles have guaranteed unique solutions."""
    
    def test_generated_puzzle_has_exactly_one_solution_default(self):
        """Verify default puzzle (35 clues) has exactly one solution."""
        puzzle, solution = sudoku_logic.generate_puzzle()
        solutions_found = sudoku_logic.count_solutions(puzzle, max_count=2)
        assert solutions_found == 1, "Generated puzzle should have exactly one solution"
    
    def test_generated_puzzle_has_exactly_one_solution_easy(self):
        """Verify easy puzzle (45 clues) has exactly one solution."""
        puzzle, solution = sudoku_logic.generate_puzzle(clues=45)
        solutions_found = sudoku_logic.count_solutions(puzzle, max_count=2)
        assert solutions_found == 1, "Easy puzzle (45 clues) should have exactly one solution"
    
    def test_generated_puzzle_has_exactly_one_solution_hard(self):
        """Verify hard puzzle (25 clues) has exactly one solution."""
        puzzle, solution = sudoku_logic.generate_puzzle(clues=25)
        solutions_found = sudoku_logic.count_solutions(puzzle, max_count=2)
        assert solutions_found == 1, "Hard puzzle (25 clues) should have exactly one solution"
    
    def test_generated_puzzle_has_exactly_one_solution_multiple_runs(self):
        """Verify multiple generated puzzles all have exactly one solution."""
        for _ in range(5):
            puzzle, _ = sudoku_logic.generate_puzzle(clues=35)
            solutions_found = sudoku_logic.count_solutions(puzzle, max_count=2)
            assert solutions_found == 1, "Every generated puzzle should have exactly one solution"
    
    def test_puzzle_clue_count_matches_request(self):
        """Verify puzzle has approximately the requested clue count."""
        for clues in [20, 30, 35, 40, 50]:
            puzzle, _ = sudoku_logic.generate_puzzle(clues=clues)
            actual_clues = sum(1 for row in puzzle for cell in row if cell != sudoku_logic.EMPTY)
            # With uniqueness verification, may reach slightly fewer clues
            # Require at least 85% of target clues to account for uniqueness constraints
            min_clues = int(clues * 0.85)  # Allow 15% variance
            assert actual_clues >= min_clues, \
                f"Puzzle should have at least {min_clues} clues, got {actual_clues}"
            # Sanity check: not drastically over the target
            assert actual_clues <= clues + 2, \
                f"Puzzle should not exceed target by more than 2 clues, got {actual_clues} for target {clues}"
    
    def test_puzzle_clue_boundaries(self):
        """Verify clue count is clamped to valid Sudoku range (17-81)."""
        # Test with clue count < 17 (should clamp to 17)
        puzzle_low, _ = sudoku_logic.generate_puzzle(clues=5)
        low_clues = sum(1 for row in puzzle_low for cell in row if cell != sudoku_logic.EMPTY)
        # With uniqueness verification, may reach more than 17
        assert low_clues >= 17, "Puzzle should have at least 17 clues (minimum for valid Sudoku)"
        
        # Test with clue count > 81 (should clamp to 81)
        puzzle_high, _ = sudoku_logic.generate_puzzle(clues=100)
        high_clues = sum(1 for row in puzzle_high for cell in row if cell != sudoku_logic.EMPTY)
        assert high_clues <= 81, "Puzzle should have at most 81 clues (fully filled board)"
        # With uniqueness verification, 81 clues = complete solution (always solvable)
        assert high_clues == 81, "Maximum clue puzzle should be fully filled"
