import copy
import random

SIZE = 9
EMPTY = 0
DIFFICULTY_CLUES = {
    'easy': 45,
    'medium': 35,
    'hard': 25,
}


def deep_copy(board):
    return copy.deepcopy(board)

def create_empty_board():
    return [[EMPTY for _ in range(SIZE)] for _ in range(SIZE)]

def is_safe(board, row, col, num):
    # Check row and column
    for x in range(SIZE):
        if board[row][x] == num or board[x][col] == num:
            return False
    # Check 3x3 box
    start_row = row - row % 3
    start_col = col - col % 3
    for i in range(3):
        for j in range(3):
            if board[start_row + i][start_col + j] == num:
                return False
    return True

def count_solutions(board, max_count=2):
    """
    Count the number of solutions for a given puzzle board.
    
    Stops searching once it finds more than max_count solutions for efficiency.
    
    Args:
        board: 9x9 Sudoku board (may have EMPTY cells)
        max_count: Stop counting after finding this many solutions (default 2)
    
    Returns:
        Number of solutions found (capped at max_count + 1)
    """
    # Create a working copy to avoid modifying the original.
    work_board = deep_copy(board)
    all_digits = (1 << SIZE) - 1
    row_masks = [0] * SIZE
    column_masks = [0] * SIZE
    box_masks = [0] * SIZE

    for row in range(SIZE):
        for col in range(SIZE):
            value = work_board[row][col]
            if value == EMPTY:
                continue
            if not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= SIZE:
                return 0

            digit_mask = 1 << (value - 1)
            box = (row // 3) * 3 + col // 3
            if (row_masks[row] | column_masks[col] | box_masks[box]) & digit_mask:
                return 0
            row_masks[row] |= digit_mask
            column_masks[col] |= digit_mask
            box_masks[box] |= digit_mask

    solution_count = [0]

    def backtrack():
        if solution_count[0] > max_count:
            return

        best_cell = None
        best_candidates = 0
        fewest_candidates = SIZE + 1

        for row in range(SIZE):
            for col in range(SIZE):
                if work_board[row][col] != EMPTY:
                    continue

                box = (row // 3) * 3 + col // 3
                used = row_masks[row] | column_masks[col] | box_masks[box]
                candidates = all_digits & ~used
                candidate_count = candidates.bit_count()
                if candidate_count == 0:
                    return
                if candidate_count < fewest_candidates:
                    best_cell = (row, col, box)
                    best_candidates = candidates
                    fewest_candidates = candidate_count
                    if candidate_count == 1:
                        break
            if fewest_candidates == 1:
                break

        if best_cell is None:
            solution_count[0] += 1
            return

        row, col, box = best_cell
        while best_candidates:
            digit_mask = best_candidates & -best_candidates
            best_candidates &= best_candidates - 1
            work_board[row][col] = digit_mask.bit_length()
            row_masks[row] |= digit_mask
            column_masks[col] |= digit_mask
            box_masks[box] |= digit_mask
            backtrack()
            row_masks[row] ^= digit_mask
            column_masks[col] ^= digit_mask
            box_masks[box] ^= digit_mask
            work_board[row][col] = EMPTY

    backtrack()
    return solution_count[0]


def is_solvable(puzzle):
    """
    Verify that a puzzle has exactly one solution.
    
    Args:
        puzzle: 9x9 Sudoku puzzle (may have EMPTY cells)
    
    Returns:
        True if puzzle has exactly one solution, False otherwise
    """
    return count_solutions(puzzle, max_count=1) == 1

def fill_board(board):
    """
    Recursively fill an empty board with a valid Sudoku solution using backtracking.
    Modifies the board in place.
    
    Args:
        board: 9x9 Sudoku board with empty cells
    
    Returns:
        True if board was successfully filled, False if no solution exists
    """
    for row in range(SIZE):
        for col in range(SIZE):
            if board[row][col] == EMPTY:
                possible = list(range(1, SIZE + 1))
                random.shuffle(possible)
                for candidate in possible:
                    if is_safe(board, row, col, candidate):
                        board[row][col] = candidate
                        if fill_board(board):
                            return True
                        board[row][col] = EMPTY
                return False
    return True


def get_clue_count_for_difficulty(difficulty=None, clues=None):
    """Resolve a clue count from either a difficulty name or legacy clues argument."""
    if difficulty is not None:
        difficulty_key = str(difficulty).strip().lower()
        if difficulty_key not in DIFFICULTY_CLUES:
            raise ValueError(f"Invalid difficulty '{difficulty}'. Valid options: easy, medium, hard")
        return DIFFICULTY_CLUES[difficulty_key]

    if clues is None:
        clues = 35

    try:
        clues = int(clues)
    except (TypeError, ValueError):
        raise ValueError('Clues must be an integer')

    return max(17, min(81, clues))


def generate_puzzle(clues=35, difficulty=None):
    """
    Generate a Sudoku puzzle with guaranteed unique solution.
    
    The puzzle is generated by:
    1. Creating a complete valid Sudoku solution via backtracking
    2. Starting from that solution, gradually removing values in small batches
    3. Verifying each accepted batch leaves exactly one solution
    4. Retrying when a board lands outside the target clue tolerance
    
    Args:
        clues: Target number of prefilled cells (default 35, range 17-81)
                Fewer clues = harder puzzle (more cells to solve)
        difficulty: Optional difficulty name: easy, medium, hard
    
    Returns:
        Tuple of (puzzle, solution) where:
        - puzzle: 9x9 grid with clues prefilled, rest are 0 (empty)
        - solution: 9x9 completely filled valid solution
        - GUARANTEE: puzzle has exactly one solution
    """
    target_clues = get_clue_count_for_difficulty(difficulty=difficulty, clues=clues)
    best_puzzle = None
    best_solution = None
    best_clue_diff = None

    for _ in range(100):
        # Step 1: Generate a complete valid solution
        board = create_empty_board()
        fill_board(board)
        solution = deep_copy(board)

        # Step 2: Remove cells while maintaining uniqueness.
        puzzle = deep_copy(board)
        cells_to_remove = [(r, c) for r in range(SIZE) for c in range(SIZE)]
        random.shuffle(cells_to_remove)

        for row, col in cells_to_remove:
            actual_clues = sum(1 for puzzle_row in puzzle for cell in puzzle_row if cell != EMPTY)
            if actual_clues <= target_clues:
                break

            removed_value = puzzle[row][col]
            puzzle[row][col] = EMPTY
            if not is_solvable(puzzle):
                puzzle[row][col] = removed_value

        actual_clues = sum(1 for row in puzzle for cell in row if cell != EMPTY)
        clue_diff = abs(actual_clues - target_clues)

        if best_puzzle is None or clue_diff < best_clue_diff:
            best_puzzle = deep_copy(puzzle)
            best_solution = deep_copy(solution)
            best_clue_diff = clue_diff

        if clue_diff == 0:
            return puzzle, solution

    if best_puzzle is not None:
        return best_puzzle, best_solution

    return puzzle, solution
