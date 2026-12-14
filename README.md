# Pac-Man

A Pac-Man game written in Python with Pygame and the assigned
`mazegenerator` package.

## Requirements

- Python 3.13 or newer
- [uv](https://docs.astral.sh/uv/)
- `make`

## Run

```sh
make install
make run
```

Or run it directly:

```sh
python3 pac-man.py config.json
```

## Controls

- Menu: Up/Down or 1-4 to choose, Enter to open, Esc to go back.
- Game: arrow keys to move, Space to pause, Esc for the menu, Q to quit.
- Pause: Up/Down or 1-3 to choose, Enter to confirm, Space to resume.
- C turns cheat mode on or off.
- N finishes the current level, but only when cheat mode is on.
- Result screen: type a name, Backspace to delete, Enter to save, Esc to skip.

## Project layout

| Path | Purpose |
| --- | --- |
| `pac-man.py` | Final launcher: reads the config and connects the backend. |
| `config.json` | Level sizes, lives, seed, time, points, and score file. |
| `src/backend/` | Real game rules, `Player` and `Ghost` classes, scores. |
| `src/common/backend_api.py` | Shared interface between backend and display. |
| `src/display/` | Menu, maze, characters, HUD, pause, and result screens. |
| `assets/` | Images used by the display. |

## Backend rules

- `Player` moves cell by cell and buffers the next requested direction.
- `Ghost` has two states: `following` chases the player through the maze,
  and `scattered` moves in random legal directions.
- Ghosts start scattered, then alternate between scattered and following.
- Two ghosts never share a maze cell; a ghost picks another direction when
  the next cell is already taken.
- A super-pacgum makes ghosts edible and turns them around. Edible ghosts run
  away from the player and are worth `points_per_ghost` when caught.
- Eating every pacgum finishes the level. Score, lives, and cheat mode carry
  over to the next level.
- Losing a life restarts the characters on the same level. Zero lives ends
  the game.
- The ten best results are saved in the configured highscore file.

## Checks

```sh
make test
make lint
make lint-strict
```
