# game_display.py — draw food and characters

[Open the code](../src/display/game_display.py)

## 1. Its job

Draw Pac-Man, ghosts, small dots, and big dots. It reads the backend's data.
It does not move characters, remove food, or add points.

`_play_game()` calls this file's drawing functions.
It supplies `screen`, `state`, `images`, `cell_size`, and `margin`.
`state` means the current game data. A Pygame surface is a picture in memory.

## 2. Its functions

- `load_images(cell_size)`: read the PNG files from the assets folder. Make
  them fit the cells. Each Pac-Man direction has its own PNG file, so the
  game does not turn the pictures. Return the prepared pictures in `images`.
- `cell_center(x, y, cell_size, margin)`: change a maze position to the middle
  of its square on the screen.
- `draw_pacgums(...)`: draw a white circle at each food position.
- `draw_game_objects(...)`: draw small dots, big dots, ghosts, then Pac-Man.

The three `Protocol` classes list the data the renderer needs. They do not
create players or ghosts. `PlayerSprite` describes the player fields,
`GhostSprite` the ghost fields, and `GameObjectState` the characters and food.

## 3. Code worth understanding

### Picture names

`IMAGE_FILES` joins picture keys to filenames.
`GHOST_IMAGE_KEYS` joins normal ghost colors to picture keys.

```python
key = GHOST_IMAGE_KEYS.get(ghost.color, "ghost-red")
```

`.get()` uses the red picture if the color is unknown. It avoids a crash.
An edible ghost uses the edible picture instead. An eaten ghost is not drawn.
An unknown player direction uses the closed-mouth Pac-Man picture.

### Position and picture size

Maze coordinates are cells, not pixels. `x` is the column; `y` is the row.
`cell_center()` uses:

```python
pixel_x = margin + x * cell_size + cell_size // 2
```

The y calculation works the same way. `// 2` gives half the cell as a whole
number. `image_size = cell_size - 6` leaves space beside the walls.
`convert_alpha()` keeps the clear parts around a sprite.

`screen.blit(image, image.get_rect(center=center))` copies the picture onto
the screen, with its middle at `center`.

## 4. Small example

For cell `(2, 3)`, size 30, and margin 4:

```python
cell_center(2, 3, 30, 4)  # returns (79, 109)
```

If the backend puts Pac-Man at `(2, 3)`, his picture is centered there.
If it removes a food position, the next drawing no longer shows that dot.
