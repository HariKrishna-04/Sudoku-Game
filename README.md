# Sudoku Game with Python Flask

This project is a responsive Sudoku game built with Python, Flask, HTML, CSS, and JavaScript. It generates valid puzzles with unique solutions and provides a complete playable experience in the browser.

## Main Features

- Easy, Medium, and Hard difficulty levels
- Sudoku puzzle generation with a guaranteed unique solution
- Hint support with marked hint cells
- Check functionality with incorrect-entry feedback
- Game timer with completion time tracking
- Top 10 scoreboard using browser `localStorage`
- Light and dark modes
- Responsive 3x3 Sudoku grid for desktop and mobile screens

## Getting Started

Follow these instructions to get a copy of the project up and running on your local machine.

### Requirements and Prerequisites

```
- Python 3
- Modern web browser such as Chrome, Firefox, or Edge
```

### Installation

1. Fork this repository to your GitHub account. (You can use the "Fork" button on the top right corner of the repository page.)

2. Clone your forked repository to your local machine.

3. Open a terminal window and navigate to the "github-copilot-python/starter" directory.

4. Create a Python virtual environment and activate it (optional but highly recommended).

```bash
python3 -m venv .venv
source .venv/bin/activate
```

5. Install required Python packages.

```bash
pip install -r requirements.txt
```

6. Run the Flask application.

```bash
python app.py
```

7. Open http://127.0.0.1:5000 in your browser.

## Running Tests

From the `starter` directory, run:

```powershell
.\.venv\Scripts\python.exe -m pytest tests -q
```

Current test result: **57 passed**.

## GitHub Copilot Usage

GitHub Copilot was used during development and review to help implement features, refactor the Sudoku logic, improve accessibility and responsive behavior, analyze test failures, and verify the completed project.

## Screenshots and Evidence

The `starter/Screenshots` folder contains the required Copilot prompts, implementation evidence, testing evidence, and review screenshots.

## Original Project Instructions

Use GitHub Copilot to refactor the code for this game to add more advanced features. The goal is to create a more modern and maintainable codebase and add additional functionality to the final product. You can use any combination of code completion and chat features, like Ask, Edit, or Agent modes.

- Errors should be handled gracefully with appropriate messages to the user.
- Implement a Sudoku board generator that creates a valid Sudoku puzzle with a unique solution.
- Add a timer to track how long it takes to solve the puzzle.
- Implement a solution checker that verifies if the user's solution is correct using event delegation.
- Add a difficulty selector to allow users to choose between easy, medium, and hard puzzles.
- Add a hint feature that provides clues for the user that are noted with unique colors.
- Add a check puzzle button that checks the current state of the board against the solution.
- User should get immediate feedback on their input, such as highlighting invalid entries.
- Top 10 scores should be saved in local storage and displayed on the page with the user's name, time taken, hints used, and difficulty level.
- The game should be responsive and work well on both desktop and mobile devices.
- UI colors should be visually appealing and accessible.
- Completed and correct puzzles should display a congratulatory message with the time taken and hints used and ask for the user's name for Top 10 times.
