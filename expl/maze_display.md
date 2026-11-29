# maze_display.py — draw maze walls

[Open the code](../src/display/maze_display.py)

## 1. Its job

Draw the walls already present in the maze data. It does not create a maze
or decide whether Pac-Man can move.

`_play_game()` calls its one function, `draw_maze(...)`, before drawing food
and characters.

## 2. Its function

### `draw_maze(screen, maze, cell_size, margin=0)`

It needs:

- `screen`: the maze drawing area below the HUD.
- `maze`: the checked grid with rows, columns, and wall values.
- `cell_size`: width and height of one cell in pixels, normally 30.
- `margin`: small border space, normally 4 in the game loop.

The outer loop reads rows with `y`. The inner loop reads columns with `x`.
For each cell, it finds the top-left pixel, checks its four walls, and draws
the walls that exist. Each line is white and two pixels wide.

## 3. Code worth understanding

```python
cell = maze.cells[y][x]
pixel_x = x * cell_size + margin
pixel_y = y * cell_size + margin
```

A maze position is a cell number, not a pixel position. These calculations
change the cell position into pixels for drawing.

The wall numbers are:

| Number | Wall |
|---|---|
| 1 | Top |
| 2 | Right |
| 4 | Bottom |
| 8 | Left |

```python
has_top_wall = bool(cell & 1)
```

`&` checks whether the top-wall bit is present. `bool()` makes the answer
`True` or `False`. The other checks use 2, 4, and 8.
A cell can hold several wall bits at once.

## 4. Small example

Cell value 5 means `1 + 4`: top and bottom walls.
The function draws those two sides only.

For cell `(2, 1)`, size 30, and margin 4, the top-left pixel is `(64, 34)`.
Its top wall runs from `(64, 34)` to `(94, 34)`.
The drawing never changes the value 5 in the maze.
