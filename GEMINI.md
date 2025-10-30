# Gemini Code Assistant Context

## Project Overview

This project, PyBuraco, is a Python-based implementation of the card game "Buraco" (also known as Canastra). It is currently a text-based game played in the console. The project is intended as a programming exercise, with the possibility of a future GUI version.

The game logic is separated into two main files:
*   `card_logic.py`: Contains the classes for cards, stacks, decks, and melds.
*   `main.py`: Contains the main game loop, player logic, and game state management.

The game can be played by two players or four players (in two teams).

## Building and Running

There are no special build steps required. The project can be run directly using Python.

To start the game, run the following command in your terminal:

```bash
python main.py
```

The game is interactive and will prompt the user for input in the console.

## Development Conventions

*   **Type Hinting:** The code makes use of Python's type hints for better readability and static analysis.
*   **Modularity:** The code is organized into modules with distinct responsibilities (e.g., `card_logic.py` for game rules, `main.py` for game flow).
