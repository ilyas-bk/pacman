# Separate playable demo

This folder keeps the game runnable until the real backend is ready.
It is **not** the final game backend. No file in `src/display` imports it.

## Run

```sh
make demo
```

Or, from the project root:

```sh
python3 -m backend_test.run_demo config.json
```

`run_demo.py` chooses `DemoConnection` from `backend_test/connection.py`.
It uses the same display screens as the final game. All temporary game
setup stays in this folder.

`make run` and `python3 pac-man.py config.json` are the final entry points.
Until the real backend is connected, they show a clear message and exit.
They do not silently use the demo.

## Controls

- Menu: Up/Down or 1-4 to choose, Enter to open, Esc to go back.
- Game: arrow keys to move, Space to pause, Esc for the menu, Q to quit.
- Pause: Up/Down or 1-3 to choose, Enter to confirm, Space to resume.
- C asks the backend to turn cheat mode on or off.
- N asks the backend to finish the current level, only when cheat mode is on.
- The HUD shows the backend's cheat-mode value. P has no action.
- Result screen: type a name, Backspace to delete, Enter to save, Esc to skip.
  Q, C, and N are normal letters in the name box.

The demo completes a cheated level without adding food points. It keeps
score, lives, and cheat mode for the next level. Cheating on the last level
opens Victory. Cheat requests do nothing during pause or after a result.
These effects live in `mock_backend.py`, not in the display.

## Real backend connection

`src/common/backend_api.py` lists the required values and actions.
A `Protocol` is a list of names the backend must provide; the backend does
not need to inherit from it.

In `pac-man.py`, replace the body of `connect_backend(config, config_path)`
with the team's real backend constructor, and add its import. Return the
connection object described below. Keep `des_main(config, connection)` and
the drawing files unchanged.

After that connection works, the final game does not need this folder.
Do not copy `mock_backend.py`, `mock_data.py`, or `mock_scores.py` into the
display. Leave the game rules in the team's real backend.

The connection provides:

- `start_game(config)` returns a fresh game backend.
- `get_highscores()` returns up to ten `(name, score)` rows, already sorted.
- `submit_name(name, state)` checks and saves the finished result. Raise
  `ValueError` with a short message for invalid names, or `OSError` for a
  file error. The display shows the error and allows a retry.

The game backend provides:

- `state`: characters, food, score, lives, level, time, status, and cheat mode.
- `maze`: the current `MazeGrid`, with `cells`, `width`, and `height`.
- `update(elapsed_seconds)`, `request_direction(direction)`, `toggle_pause()`.
- `request_cheat("toggle_mode")` and `request_cheat("complete_level")`.
  The backend must also reject completion when cheat mode is off.

`status_display.py` lists the result and score fields. `game_display.py`
lists the character and food fields. Coordinates are maze cells, not pixels.
The backend owns all game rules, name checks, score sorting, and file storage.
Names use 1-10 ASCII letters, numbers, and spaces in this demo.

## Limits

Ghost AI, timing rules, food placement, and level completion here are only
for display practice. Test the real backend after connecting it.
The subject's Pygame/MLX function-equivalence rule is still unresolved;
this folder does not prove that the graphics API is allowed for submission.
