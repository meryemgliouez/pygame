# Space Invaders - Pygame Project

A 2D Space Invaders game built with Python and Pygame for an academic project.

## Features
- **Screens**: Home Menu, Gameplay, Pause, and Game Over.
- **Mechanics**: 
    - Smooth player movement and shooting.
    - Enemy fleet with scaling difficulty (speed increases with levels).
    - Collision detection and score system.
    - Multiple lives system.
- **Advanced Features**:
    - **High Score**: Persists across game sessions in `data/high_score.txt`.
    - **Pause System**: Press `P` or `Esc` to pause/resume.
    - **Procedural Graphics**: Optimized shapes and colors for a sleek retro feel.
    - **Animations**: Explosion effects upon destruction.

## Requirements
- Python 3.10+
- Pygame

## Installation
1. Ensure you have Python installed.
2. Install Pygame:
   ```bash
   pip install pygame
   ```

## How to Play
- **Run the game**:
  ```bash
  python main.py
  ```
- **Controls**:
    - `Space`: Start game / Shoot / Replay
    - `Left / Right` (or `A / D`): Move spaceship
    - `P` or `Esc`: Pause game
    - `Q`: Quit (on Game Over screen)

## Project Structure
- `main.py`: Entry point.
- `game_engine.py`: Core game logic and state management.
- `sprites.py`: Entity classes (Player, Enemy, etc.).
- `constants.py`: Configuration and settings.
- `assets/`: Assets folder (can be populated with custom images/sounds).
- `data/`: High score storage.

## Credits
Developed as part of an academic Python/Pygame project.
Inspired by the original Space Invaders (1978).
