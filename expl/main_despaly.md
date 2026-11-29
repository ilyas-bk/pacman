# main_despaly.py — run the screens

[Open the code](../src/display/main_despaly.py)

## 1. Its job

This file joins the screens and the backend. The backend is the part that
owns game rules. The display asks it for current data and draws that data.

Both launchers call `des_main(config, connection)`.
`config` is the checked settings. `connection` starts games and handles scores.

## 2. Its functions

### `des_main()` — menu and new games

1. Start Pygame, the window and drawing library.
2. Ask the connection for saved scores.
3. Open the main menu.
4. If the player chooses Start, ask for a fresh game backend.
5. Call `_play_game()`.
6. Open the menu again, or close the program.

Scores are read again before each menu. This lets a new saved score appear.
If loading scores fails, the menu shows a short error.

### `_play_game()` — one game

It repeats these steps for each frame. A frame is one picture of the game:

1. Measure the time since the last frame.
2. Ask the backend to update the game.
3. Read the new state and maze.
4. Draw the HUD, walls, food, characters, and pause screen.
5. Show the picture and read keys.

When the backend says victory or game over, it opens the result screen.

## 3. Code worth understanding

### Time

```python
elapsed_ms = clock.tick(30)
elapsed_seconds = elapsed_ms / 1000
backend.update(elapsed_seconds)
```

`tick(30)` limits the loop to about 30 frames per second.
The clock returns milliseconds. Dividing by 1000 gives seconds for the backend.

### Two drawing areas

`screen` is the whole window. `maze_screen` is the area below the HUD.
The HUD is the score/lives/time area at the top. Walls and characters are drawn
only in `maze_screen`, so they do not cover the HUD.

One cell is 30 pixels wide. `margin = 4` adds a small border. A different maze
size changes the window size. Images and fonts are reused, not loaded per frame.

### Keys and return values

Arrows send direction requests. Space asks for pause. C asks to change cheat
mode. N asks to finish the level only when the backend says cheat mode is on.

During pause, arrows choose an option instead of moving Pac-Man.
`pause_choice` is 0 for Continue, 1 for Main Menu, and 2 for Exit.

`_play_game()` returns `True` for the menu and `False` to quit.
`finally: pygame.quit()` closes Pygame when `des_main()` ends, even after an error.

## 4. Small example

Press Right: the display calls `backend.request_direction("right")`.
The backend later checks the wall and changes the player position.
The next frame draws Pac-Man there. This file does not move Pac-Man itself.
