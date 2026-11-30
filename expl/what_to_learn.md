# What to learn from your Pac-Man display

This guide is only about learning. It is not a project report or a list
of unfinished work. Read the lessons in order. Try the small questions
before opening the linked guide.

## 1. Understand the Python data

Learn what these values mean and where they help:

| Python idea | Example | Meaning in this project |
| --- | --- | --- |
| `int` | `score = 20` | A whole number, such as points. |
| `float` | `remaining_time = 12.5` | A number that can have a decimal part. |
| `str` | `direction = "right"` | Text. |
| `bool` | `paused = True` | Yes or no: `True` or `False`. |
| Tuple | `(2, 3)` | Values kept together, such as a position. |
| List | `[row1, row2]` | Items in an order, such as maze rows. |
| Set | `{(2, 3), (4, 1)}` | Unique items, such as food positions. |
| Dictionary | `{"lives": 3}` | Values found by a name, called a key. |

`config["lives"]` reads a dictionary value.
`state.score` reads an **attribute**: a named value on an object.
These are two different ways to find data.

**Try:** Why is a set useful for food positions?
Because one position should not appear twice, and we can check if it is present.

## 2. Use small functions and clear files

A function does one job. Its inputs are called **parameters**.
`return` sends an answer back to the code that called it.

```python
def cell_left(x: int, cell_size: int, margin: int) -> int:
    return margin + x * cell_size

pixel_x = cell_left(2, 30, 4)  # 64
```

This is a small teaching example, not a new function in the game.
The `int` hints say that the inputs and answer should be whole numbers.
They help readers and type-checking tools. They do not check inputs by themselves.

Learn to split code into files with clear jobs and use `import` to share it.
Do not put the whole game into one large function.

Read: [how the screens work together](main_despaly.md).

## 3. Separate drawing from game rules

The display reads data and draws it. The backend decides game changes.

Example: after the player presses Right, the display sends
`backend.request_direction("right")`. The backend checks the wall.
The display later draws the position it receives.

Drawing code must not move the player, remove food, or add points.
This makes each part easier to test and lets two teammates work separately.

A **class** describes a kind of object. Its objects can hold data and functions.
A `Protocol` class lists the values and functions another object must provide.
It is an agreement, not the game logic.

For example, a backend can provide `state.score` and `request_direction()`
without inheriting from the display's Protocol classes.

**Try:** Who decides that touching a ghost removes a life?
The backend. The display only shows the new life count.

Read: [the shared API](../src/common/backend_api.py).

## 4. Understand the game loop and events

A **frame** is one picture of the game. The game loop repeats:

1. Measure the time since the last frame.
2. Ask the backend to update.
3. Read the current data and draw it.
4. Show the picture.
5. Read the player's actions.

An **event** is something that happened, such as a key press or window close.
`pygame.event.get()` gives the waiting events.
`pygame.display.flip()` shows the finished picture.

Learn `while` for repeating the screen and `for` for reading events or
walking through maze cells. Use `if` and `elif` to choose an action.
Always handle the window-close event so the player can leave.

Read: [the main display loop](main_despaly.md).

## 5. Turn maze cells into pixels

A maze position uses cells. A screen position uses **pixels**,
the tiny dots that form the picture.

- `x` is the column, from left to right.
- `y` is the row, from top to bottom.
- Read the maze with `cells[y][x]`: row first, then column.

With cell size 30 and margin 4, find the centre of cell `(2, 3)`:

```python
pixel_x = 4 + 2 * 30 + 30 // 2  # 79
pixel_y = 4 + 3 * 30 + 30 // 2  # 109
```

`//` divides and gives a whole-number result.
These coordinates are inside the maze drawing area, not the whole window.
The HUD is above that area. HUD means the game information area.

**Try:** Why do we add half the cell size?
To find the centre, instead of the top-left corner.

Read: [character drawing](game_display.md).

## 6. Read the maze wall numbers

Each cell number can hold several wall flags:

- `1`: top.
- `2`: right.
- `4`: bottom.
- `8`: left.

A **bit** is a small on/off value inside a number.
The `&` operator checks the bits shared by two numbers.

```python
cell = 5  # 1 + 4: top and bottom walls
has_top_wall = bool(cell & 1)     # True
has_right_wall = bool(cell & 2)   # False
```

For movement, a passage must be open on both cells' touching sides.
Drawing a wall and deciding if movement is allowed are different jobs.

Read: [wall drawing](maze_display.md) and [maze data](maze.md).

## 7. Draw images and text without loading them every frame

Learn these Pygame tools:

- `Surface`: an area that holds a picture.
- `blit()`: put one picture onto another drawing area.
- `font.render()`: turn text into a picture that can be drawn.
- `get_rect()`: get a box that helps place a picture.
- `convert_alpha()`: prepare an image while keeping its transparent parts.

Prepare images and fonts once, then reuse them while drawing.
Repeated file loading does extra work and can slow the screen.

Draw from back to front. For example, draw food before characters so that
Pac-Man appears over food, not behind it.

Read: [images and characters](game_display.md) and [menu text](menu_display.md).

## 8. Measure time instead of counting frames

Different computers can draw at different speeds.
Use measured time when asking the backend to update.

```python
elapsed_ms = 50
elapsed_seconds = elapsed_ms / 1000  # 0.05
```

The Pygame clock gives milliseconds. The backend receives seconds.
`Clock.tick(30)` limits the loop to about 30 frames per second;
it does not promise that every frame takes exactly the same time.

Also learn text formatting: `61` seconds should appear as `01:01`.
Formatting the timer is a display job. Deciding what happens at zero is not.

Read: [time in the HUD](hud_display.md).

## 9. Give keys the right job on each screen

Learn to use screen state: values that tell us which screen or mode is active.

- During play, arrows request movement.
- During pause, arrows choose a pause option.
- During name entry, text events add letters. Q is a letter, not Quit.

The menu uses a selection number. Python starts counting at zero,
so choice 3 has index 2. Number keys select; Enter opens the choice.

Keep drawing separate from reading keys when possible.
Then drawing one screen does not secretly change the selected page.

Read: [menu controls](menu_display.md) and [pause and name entry](status_display.md).

## 10. Handle files, bad input, and cleanup

JSON is text that stores structured data, such as settings.
Learn to read it, check the types and ranges, and report errors clearly.
A default is a safe value used when one setting is missing or invalid.
Broken JSON is different: the program cannot decode it normally.

`with open(...)` closes a file even if reading fails.
`try` and `except` let the program handle a known error.
`finally` runs cleanup when leaving the block, including after an error.
In this project, cleanup closes Pygame and stops name text input.

For score saving, learn this split: the display sends the name and shows
feedback; the backend checks the name and writes the file.
Never show “saved” when saving failed.

Read: [safe settings](config.md) and [save feedback](status_display.md).

## 11. Check your understanding, not only the code style

flake8 checks code style and some mistakes.
mypy checks whether the declared types fit how values are used.
Neither tool proves that a menu looks right or that its buttons work.
You must also run the app and try its screens.

You understand the main ideas when you can explain these without copying:

1. What happens between pressing Right and seeing Pac-Man move?
2. Why is maze data read with `cells[y][x]`?
3. Why does drawing run many times, but image loading does not?
4. Why does an arrow key have a different job during pause?
5. Why does the backend save scores instead of the menu?
6. Why can a program pass code checks but still have a broken screen?
