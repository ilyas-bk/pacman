# maze.py — check and use maze data

[Open the code](../src/display/maze.py)

## 1. Its job

Ask the assigned outside package for a maze. Check the result and give the
program a simple `MazeGrid` object. This file does not write a new generator.

The demo connection calls `generate_maze()`. Drawing uses the returned grid.
The temporary backend also uses its movement checks.

## 2. Its functions and class

### `generate_maze(width, height, seed=0)`

Check the sizes are whole numbers from 15 to 25. Check the seed is a whole
number, zero or more. Then call the outside package:

```python
generator = MazeGenerator(
    size=(width, height),
    perfect=False,
    seed=seed,
)
```

`perfect=False` asks for a maze that can have extra passages.
A positive seed repeats its random choices. Seed 0 asks for fresh choices.
The config loader accepts positive seeds, but this function also accepts 0.

Copy the wall rows and return a `MazeGrid` with the package entry and exit.
If the package fails, raise `MazeGenerationError`, so the launcher can show
a short error.

### `MazeGrid`

This object holds `cells`, `entry`, and `exit`.
`@dataclass` makes its setup function from these fields.
Its methods are:

| Method | Job |
|---|---|
| `__post_init__()` | Automatically check non-empty, equal-size rows, cell values 0-15, and entry/exit inside the grid. |
| `width`, `height` | Read the column and row counts as properties. |
| `inside(position)` | Check that a position is inside the grid. |
| `cell(position)` | Return its wall value, or `None` outside. |
| `is_open(position)` | Check it exists and is not fully closed value 15. |
| `can_move(position, direction)` | Check that the passage to the next cell is open. |
| `available_moves(position)` | List the legal directions and next positions. |

## 3. Code worth understanding

A position is `(x, y)`: column first, row second.
Read the wall data as `cells[y][x]`: row first, column second.
`entry` and `exit` belong to the generator; reaching the exit is not the
Pac-Man food-completion rule.

`DIRECTIONS["right"]` is `(1, 0, 2, 8)`:
move one column right, keep the row, check the current right wall (2),
then check the next cell's left wall (8).

```python
return not (current_cell & wall) and not (next_cell & opposite_wall)
```

`&` checks a wall bit. `not` means that wall must be absent.
Both sides must be open, not only the starting side.

## 4. Small example

```python
from src.display.maze import generate_maze

maze = generate_maze(15, 15, 42)
print(maze.width, maze.height)  # 15 15
print(maze.can_move(maze.entry, "right"))  # True or False
```

This only checks a possible move. It does not change a player position.
