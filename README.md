# PAC-MAN: A Maze Game

PAC-MAN: A Maze Game is a Python Turtle-based recreation where players collect pellets, activate power pellets, and evade enemies. It includes manual and AI modes, with the AI using tabular Q-learning to improve movement through rewards and saved learned values.

## Features

- Manual keyboard controls
- AI-controlled gameplay with epsilon-greedy tabular Q-learning
- Pellets, power pellets, enemies, win/loss states, and a HUD
- Persistent learned Q-values between runs

## Requirements

- Python 3
- A working Tk installation for the built-in `turtle` module

## Run

```powershell
python main.py
```

Choose **AI AGENT** or **MANUAL** from the menu.

## Project Files

- `main.py`: Main game loop, menu, controls, and AI integration
- `ai.py`: Tabular Q-learning agent
- `actors.py`: Player and enemy movement and collision logic
- `constants.py`: Game dimensions, speeds, and settings
- `mazes.py`: Maze layouts and coordinate generation
- `renderer.py`: Turtle renderer and HUD

The agent stores learned values in `q_table.json`. Delete this file to reset the AI.
