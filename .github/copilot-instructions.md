# Copilot Instructions

This repository contains a Python Flask Sudoku application.

## Project Structure

- Keep Flask routes and request handling in `starter/app.py`.
- Keep reusable Sudoku generation and validation logic in `starter/sudoku_logic.py`.
- Keep frontend behavior in `starter/static/main.js`.
- Keep game state session-scoped; do not introduce global game state.

## Behavior and Contracts

- Preserve the JSON contracts of `/new`, `/hint`, and `/check` unless a requirement explicitly requires a change.
- Generated puzzles must have exactly one solution.
- Validate and handle all user input defensively on the server.
- Preserve existing behavior and public interfaces unless the task requires otherwise.

## Testing and Scope

- Use `pytest` for tests.
- Add focused regression coverage for behavioral changes and run the relevant tests after editing.
- Avoid changing unrelated files or features.
- Before editing, state assumptions, affected files, and proposed tests.
- After editing, run the relevant tests and report the result.
