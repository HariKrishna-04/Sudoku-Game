// Client-side rendering and interaction for the Flask-backed Sudoku
const SIZE = 9;
const SCOREBOARD_STORAGE_KEY = 'sudokuTopScores';
const THEME_STORAGE_KEY = 'sudokuTheme';
let puzzle = [];
let currentDifficulty = 'medium';
let currentHintsUsed = 0;
let gameCompleted = false;

function getPreferredTheme() {
  try {
    const savedTheme = localStorage.getItem(THEME_STORAGE_KEY);
    if (savedTheme === 'light' || savedTheme === 'dark') {
      return savedTheme;
    }
  } catch (error) {
    // Use the system preference when theme storage is unavailable.
  }

  return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches
    ? 'dark'
    : 'light';
}

function applyTheme(theme) {
  document.documentElement.dataset.theme = theme;
  const toggle = document.getElementById('theme-toggle');
  if (toggle) {
    const darkModeActive = theme === 'dark';
    toggle.setAttribute('aria-pressed', darkModeActive.toString());
    toggle.innerText = darkModeActive ? 'Light mode' : 'Dark mode';
  }
}

function saveTheme(theme) {
  try {
    localStorage.setItem(THEME_STORAGE_KEY, theme);
  } catch (error) {
    // The theme still applies for the current page when storage is unavailable.
  }
}

function toggleTheme() {
  const nextTheme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  applyTheme(nextTheme);
  saveTheme(nextTheme);
}

const gameTimer = {
  intervalId: null,
  startedAt: null,

  formatElapsed(seconds) {
    const minutes = Math.floor(seconds / 60).toString().padStart(2, '0');
    const remainingSeconds = (seconds % 60).toString().padStart(2, '0');
    return `${minutes}:${remainingSeconds}`;
  },

  render() {
    const timer = document.getElementById('timer');
    if (!timer || this.startedAt === null) {
      return;
    }

    const elapsedSeconds = Math.floor((Date.now() - this.startedAt) / 1000);
    timer.innerText = `Time: ${this.formatElapsed(elapsedSeconds)}`;
  },

  elapsedSeconds() {
    if (this.startedAt === null) {
      return 0;
    }
    return Math.floor((Date.now() - this.startedAt) / 1000);
  },

  start() {
    this.stop();
    this.startedAt = Date.now();
    this.render();
    this.intervalId = setInterval(() => this.render(), 1000);
  },

  stop() {
    const elapsed = this.elapsedSeconds();
    if (this.intervalId !== null) {
      clearInterval(this.intervalId);
      this.intervalId = null;
    }
    this.render();
    return elapsed;
  },
};

function sortScores(scores) {
  return scores.sort((first, second) => first.completionTime - second.completionTime);
}

function trimScores(scores) {
  return scores.slice(0, 10);
}

function loadScores() {
  try {
    const stored = localStorage.getItem(SCOREBOARD_STORAGE_KEY);
    if (!stored) {
      return [];
    }

    const scores = JSON.parse(stored);
    if (!Array.isArray(scores)) {
      return [];
    }

    return scores.filter((score) => (
      score &&
      typeof score.playerName === 'string' &&
      typeof score.completionTime === 'number' &&
      Number.isFinite(score.completionTime) &&
      typeof score.difficulty === 'string' &&
      typeof score.hintsUsed === 'number' &&
      Number.isFinite(score.hintsUsed)
    ));
  } catch (error) {
    return [];
  }
}

function saveScores(scores) {
  try {
    localStorage.setItem(SCOREBOARD_STORAGE_KEY, JSON.stringify(trimScores(sortScores(scores))));
  } catch (error) {
    // Storage may be unavailable; the game remains playable without scores.
  }
}

function renderScores() {
  const list = document.getElementById('scoreboard-list');
  if (!list) {
    return;
  }

  list.innerHTML = '';
  const scores = trimScores(sortScores(loadScores()));
  scores.forEach((score) => {
    const item = document.createElement('li');
    item.innerText = `${score.playerName} - ${gameTimer.formatElapsed(score.completionTime)} - ${score.difficulty} - ${score.hintsUsed} hint(s)`;
    list.appendChild(item);
  });
}

function addCompletedScore(completionTime) {
  const playerNameInput = document.getElementById('player-name');
  const playerName = playerNameInput.value.trim() || 'Player';
  const scores = loadScores();
  scores.push({
    playerName,
    completionTime,
    difficulty: currentDifficulty,
    hintsUsed: currentHintsUsed,
  });
  saveScores(scores);
  renderScores();
}

function getCellIndex(row, col) {
  return row * SIZE + col;
}

function getBoardFromInputs() {
  const boardDiv = document.getElementById('sudoku-board');
  const inputs = boardDiv.getElementsByTagName('input');
  const board = Array.from({ length: SIZE }, () => Array(SIZE).fill(0));

  for (let row = 0; row < SIZE; row += 1) {
    for (let col = 0; col < SIZE; col += 1) {
      const input = inputs[getCellIndex(row, col)];
      const value = input.value;
      board[row][col] = value ? parseInt(value, 10) : 0;
    }
  }

  return board;
}

function isPlacementValid(board, row, col, value) {
  if (value === '' || value === null || value === 0) {
    return true;
  }

  const num = Number(value);
  if (!Number.isInteger(num) || num < 1 || num > 9) {
    return false;
  }

  for (let i = 0; i < SIZE; i += 1) {
    if (i !== col && board[row][i] === num) {
      return false;
    }
  }

  for (let i = 0; i < SIZE; i += 1) {
    if (i !== row && board[i][col] === num) {
      return false;
    }
  }

  const startRow = Math.floor(row / 3) * 3;
  const startCol = Math.floor(col / 3) * 3;

  for (let r = startRow; r < startRow + 3; r += 1) {
    for (let c = startCol; c < startCol + 3; c += 1) {
      if ((r !== row || c !== col) && board[r][c] === num) {
        return false;
      }
    }
  }

  return true;
}

function clearCheckHighlights() {
  const boardDiv = document.getElementById('sudoku-board');
  const inputs = boardDiv.getElementsByTagName('input');

  for (let idx = 0; idx < inputs.length; idx += 1) {
    const input = inputs[idx];
    if (!input.disabled) {
      input.classList.remove('incorrect');
    }
  }
}

function clearLiveValidationHighlights() {
  const boardDiv = document.getElementById('sudoku-board');
  const inputs = boardDiv.getElementsByTagName('input');

  for (let idx = 0; idx < inputs.length; idx += 1) {
    const input = inputs[idx];
    if (!input.disabled) {
      input.classList.remove('invalid');
    }
  }
}

function validateCellInput(input) {
  if (!input) {
    return;
  }

  if (input.disabled) {
    input.classList.remove('invalid');
    input.setAttribute('aria-invalid', 'false');
    return;
  }

  input.classList.remove('incorrect');

  const row = Number(input.dataset.row);
  const col = Number(input.dataset.col);
  const value = input.value;
  const board = getBoardFromInputs();
  const isValid = !value || isPlacementValid(board, row, col, value);

  input.classList.toggle('invalid', !isValid);
  input.setAttribute('aria-invalid', (!isValid).toString());
  input.setAttribute('aria-label', `Row ${row + 1}, Column ${col + 1}${isValid ? '' : ', invalid entry'}`);
  if (!isValid) {
    document.getElementById('message').innerText = `Invalid entry in row ${row + 1}, column ${col + 1}.`;
  }
}

function attachCellInputHandler(input) {
  input.addEventListener('input', (event) => {
    const value = event.target.value.replace(/[^1-9]/g, '');
    event.target.value = value;
    validateCellInput(event.target);
  });
}

function createBoardElement() {
  const boardDiv = document.getElementById('sudoku-board');
  boardDiv.innerHTML = '';

  for (let i = 0; i < SIZE; i += 1) {
    const rowDiv = document.createElement('div');
    rowDiv.className = 'sudoku-row';
    rowDiv.setAttribute('role', 'row');

    for (let j = 0; j < SIZE; j += 1) {
      const input = document.createElement('input');
      input.type = 'text';
      input.maxLength = 1;
      input.className = 'sudoku-cell';
      input.setAttribute('role', 'gridcell');
      input.setAttribute('aria-label', `Row ${i + 1}, Column ${j + 1}`);
      input.setAttribute('aria-invalid', 'false');
      input.dataset.row = i;
      input.dataset.col = j;
      attachCellInputHandler(input);
      rowDiv.appendChild(input);
    }

    boardDiv.appendChild(rowDiv);
  }
}

function renderPuzzle(puz) {
  puzzle = puz;
  createBoardElement();
  const boardDiv = document.getElementById('sudoku-board');
  const inputs = boardDiv.getElementsByTagName('input');

  for (let i = 0; i < SIZE; i += 1) {
    for (let j = 0; j < SIZE; j += 1) {
      const idx = getCellIndex(i, j);
      const val = puzzle[i][j];
      const inp = inputs[idx];

      inp.classList.remove('invalid', 'prefilled', 'hinted');

      if (val !== 0) {
        inp.value = val;
        inp.disabled = true;
        inp.classList.add('prefilled');
        inp.setAttribute('aria-label', `Row ${i + 1}, Column ${j + 1}, prefilled ${val}`);
      } else {
        inp.value = '';
        inp.disabled = false;
      }
    }
  }
}

async function applyHint() {
  const res = await fetch('/hint', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ board: getBoardFromInputs() }),
  });
  const data = await res.json();
  const msg = document.getElementById('message');

  if (data.error) {
    msg.style.color = '#d32f2f';
    msg.innerText = data.error;
    return;
  }

  const input = document.querySelector(`input[data-row="${data.row}"][data-col="${data.col}"]`);
  if (!input) {
    msg.style.color = '#d32f2f';
    msg.innerText = 'Could not apply hint.';
    return;
  }

  input.value = data.value;
  input.disabled = true;
  input.classList.remove('invalid');
  input.classList.add('hinted');
  currentHintsUsed = data.hints_used;
  msg.style.color = '#388e3c';
  msg.innerText = `Hint used: ${data.hints_used}`;
}

async function newGame() {
  const difficultyInput = document.getElementById('difficulty');
  currentDifficulty = difficultyInput ? difficultyInput.value : 'medium';
  const res = await fetch(`/new?difficulty=${encodeURIComponent(currentDifficulty)}`);
  const data = await res.json();
  renderPuzzle(data.puzzle);
  gameTimer.start();
  gameCompleted = false;
  currentHintsUsed = 0;
  document.getElementById('message').innerText = '';
}

function applyCheckHighlights(incorrectSet) {
  const boardDiv = document.getElementById('sudoku-board');
  const inputs = boardDiv.getElementsByTagName('input');

  for (let idx = 0; idx < inputs.length; idx += 1) {
    const input = inputs[idx];
    if (input.disabled) {
      continue;
    }

    input.classList.remove('invalid');
    input.classList.remove('incorrect');
      input.setAttribute('aria-invalid', 'false');

    if (incorrectSet.has(idx)) {
      input.classList.add('incorrect');
        input.setAttribute('aria-invalid', 'true');
        input.setAttribute('aria-label', `Row ${input.dataset.row * 1 + 1}, Column ${input.dataset.col * 1 + 1}, incorrect entry`);
    }
  }
}

async function checkSolution() {
  const boardDiv = document.getElementById('sudoku-board');
  const inputs = boardDiv.getElementsByTagName('input');
  const board = [];

  for (let i = 0; i < SIZE; i += 1) {
    board[i] = [];
    for (let j = 0; j < SIZE; j += 1) {
      const idx = getCellIndex(i, j);
      const val = inputs[idx].value;
      board[i][j] = val ? parseInt(val, 10) : 0;
    }
  }

  const res = await fetch('/check', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({board})
  });
  const data = await res.json();
  const msg = document.getElementById('message');

  if (data.error) {
    msg.style.color = '#d32f2f';
    msg.innerText = data.error;
    return;
  }

  clearLiveValidationHighlights();
  const incorrect = new Set(data.incorrect.map(x => x[0] * SIZE + x[1]));
  applyCheckHighlights(incorrect);

  if (incorrect.size === 0) {
    const completionTime = gameTimer.stop();
    if (!gameCompleted) {
      addCompletedScore(completionTime);
      gameCompleted = true;
    }
    msg.style.color = '#388e3c';
    msg.innerText = 'Congratulations! You solved it!';
  } else {
    msg.style.color = '#d32f2f';
    msg.innerText = 'Some cells are incorrect.';
  }
}

// Wire buttons
window.addEventListener('load', () => {
  applyTheme(getPreferredTheme());
  document.getElementById('new-game').addEventListener('click', newGame);
  document.getElementById('hint-cell').addEventListener('click', applyHint);
  document.getElementById('check-solution').addEventListener('click', checkSolution);
  document.getElementById('theme-toggle').addEventListener('click', toggleTheme);
  renderScores();
  // initialize
  newGame();
});