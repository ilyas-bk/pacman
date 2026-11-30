# Pac-Man — the project and your display work

This is the main guide. It explains the project, your job, the tools,
the hard parts, and the work that is still open.
Use the other guides only when you want more detail about one display file.

## 1. What are we building?

We are building a Pac-Man game in Python. The player moves through a maze,
eats food, gains points, and avoids ghosts. Big food gives a short power
that lets the player eat ghosts. The player starts with three lives.
The game needs at least ten levels.

The program also needs a menu, help, saved scores, a pause screen,
and a win or loss screen with a name box.

There are two main parts:

- **Display:** the part the player sees and uses. This is your main job.
- **Backend:** the part that decides the game rules. Your teammate builds it.

The display works with a separate playable demo now.
The team's real backend is not connected yet. This means the whole final
project is **not finished**, even though the display screens are in place.

## 2. What do we use, and why?

| Tool or file type | Why we use it |
| --- | --- |
| Python 3.13 or newer | Write the program. |
| Pygame | Open windows, draw pictures and text, read keys, and measure time. |
| Assigned `mazegenerator` package | Build maze data. We must not change this package. |
| PNG images | Show Pac-Man, ghosts, and the menu background. |
| JSON | Store settings and saved score data as text. |
| `uv` | Prepare the Python environment and install project packages. |
| Makefile | Give short commands such as `make demo`. |
| flake8 | Check code style and some simple mistakes. |
| mypy | Check that the types of values fit the code. |

A **package** is code that we can use in our project.
An **environment** is a separate place for this project's Python packages.
It helps us avoid mixing them with other projects.

### Start the current demo

You need Python, `uv`, and `make` installed. Keep the supplied maze wheel
in the project too. A wheel is a ready-to-install Python package file.

Open a terminal in the project folder, then run:

```sh
make install
make demo
```

`make install` runs `uv sync`. `make demo` opens the display with temporary
game data. You need a desktop session to see the Pygame window.

`make run` is the final launcher. It currently reports that the real backend
is missing and exits. It does not secretly start the demo.

For code checks, use `make lint` when flake8 and mypy are installed and
available in the terminal. These tools are not listed in the app's current
dependency list. A code check does not replace playing the game.

## 3. Where are the main parts?

| Place | Its job |
| --- | --- |
| [pac-man.py](../pac-man.py) | Read settings and connect the final backend to the display. |
| [config.json](../config.json) | Hold level sizes, time, points, seed, and score filename. |
| [src/display/](../src/display/) | Your screens, drawing code, settings reader, and maze wrapper. |
| [src/common/backend_api.py](../src/common/backend_api.py) | List the data and actions the display needs from a backend. |
| [backend_test/](../backend_test/) | Keep the temporary playable backend and its separate launcher. |
| [src/game/status.py](../src/game/status.py) | An unfinished game-state sketch, not the connected final backend. |
| [assets/](../assets/) | Keep the eleven images used by the display. |
| [Makefile](../Makefile) | Hold install, run, demo, and code-check commands. |
| [pyproject.toml](../pyproject.toml) | List Python requirements, app packages, and tool settings. |
| [expl/](./) | Explain the project and each display file. |

The maze wrapper uses the assigned generator with `perfect=False`.
It does not replace the generator. It checks the returned grid and gives
our code an easy way to read cells and walls.

A **seed** is a number used to repeat a maze. The final game must use the
required fixed seed for the first level and random generation for later
levels. The demo currently reuses the configured seed for all levels.

## 4. How does the whole program work?

1. The launcher reads and checks the configuration file.
2. It creates a backend connection and gives it to `des_main()`.
3. The display asks the connection for saved scores and opens the menu.
4. Start Game asks the connection for a fresh game.
5. The game loop asks the backend to update, then reads its current data.
6. The display draws that data and reads the player's keys.
7. The backend decides when the game is won or lost.
8. The display opens the result screen. The backend checks and saves the name.
9. The menu opens again, or the program closes.

A **state** is the current game data: positions, food, score, lives,
level, time, and flags such as `paused` or `won`.

### Example: the player presses Right

The display sends `backend.request_direction("right")`.
The backend checks the wall and decides if Pac-Man can move.
The display reads the position after an update and draws Pac-Man there.

The display must not change `state.player.x` itself.
It also must not add points or remove food.

The shared API is the agreement between both parts. Here, **API** means
the names of the data and actions they share. Python `Protocol` classes
write down that agreement. They do not contain the game rules or check
every value while the game runs.

The API file is outside the display folder, but it still refers to some
small types defined in display files. Both teammates must use the same
field names and value types.

## 5. What is your job, and what is already there?

Your job is to make the game clear to see and easy to control.
These parts are already implemented for use with the demo:

| Your part | What it does | Read more |
| --- | --- | --- |
| Screen flow | Join the menu, game, pause, and results. | [main_despaly.md](main_despaly.md) |
| Main menu | Start, Highscores, Instructions, and Exit. | [menu_display.md](menu_display.md) |
| Maze drawing | Turn wall data into lines. | [maze_display.md](maze_display.md) |
| Game objects | Draw food, Pac-Man, and normal or edible ghosts. | [game_display.md](game_display.md) |
| HUD | Show score, lives, level, time, and cheat mode. HUD means the game information area. | [hud_display.md](hud_display.md) |
| Pause and results | Show pause choices, win/loss, name entry, and save errors. | [status_display.md](status_display.md) |
| Settings | Read JSON, warn about bad values, and use safe defaults. | [config.md](config.md) |
| Maze wrapper | Check maze data and offer wall checks. | [maze.md](maze.md) |

Your code also sends movement, pause, and cheat requests.
C asks to turn cheat mode on or off. N asks to finish a level only when
cheat mode is on. The backend must check that rule too.

The result screen limits the name box to ten characters.
The backend decides whether the name is valid and saves the score.
While typing a name, Q, C, and N are letters, not game commands.

### What is not the display's job?

The backend owns movement rules, ghost choices, collisions, food collection,
points, lives, power duration, level changes, and win/loss decisions.
It also owns name rules, score sorting, and score files.

The display may show `02:00`. It must not decide what happens when time runs out.

## 6. What do you need before building a screen?

Start with these questions, before writing a big loop:

1. **What must the screen show?** Write the text, pictures, and buttons first.
2. **What data does it need?** For example, the HUD needs score, lives, level,
   time, and cheat mode. Agree on these names with the backend teammate.
3. **What can the player do?** List the keys and the action for each key.
4. **Where does each item go?** Choose window size, text size, spacing, and colours.
5. **How does the screen end?** Decide how to go back, start a game, or quit.
6. **What can fail?** Plan a clear message for missing images or score errors.

Useful Pygame tools in this project:

- `Surface`: an area that holds a picture. The window is one drawing area.
- `font.render()`: turn text into a picture.
- `blit()`: put one picture onto another area.
- `pygame.draw`: draw walls, food circles, and boxes.
- `pygame.event.get()`: read events, such as a key press or window close.
- `pygame.display.flip()`: show the completed picture.
- `Clock.tick(30)`: limit drawing to about 30 frames each second and measure time.

A **frame** is one picture of the game. A simple build order is:
open a window, draw fixed content, add keys, use demo data, then connect the
real backend. Build one screen at a time.

Load and prepare images after opening the window. Reuse images and fonts
instead of loading them again for every frame.

## 7. What hard parts did we need to solve?

### The real backend was not ready

We needed to play and check the screens without it.
The separate `backend_test/` demo solves this. No display file imports it,
and the final launcher does not depend on it.

### Maze positions are not screen positions

A maze uses cells. A screen uses **pixels**, the tiny dots that form a picture.
`x` is the column and `y` is the row. Read the grid with `cells[y][x]`.

With a cell size of 30 and a margin of 4, cell `(2, 3)` has this centre:

```python
pixel_x = 4 + 2 * 30 + 30 // 2  # 79
pixel_y = 4 + 3 * 30 + 30 // 2  # 109
```

These values are inside the maze drawing area. That area starts below
the 88-pixel HUD, so the centre in the whole window is `(79, 197)`.
Mixing these two areas can put characters over the HUD.

### The maze size can change

The game window uses the current maze width and height.
It changes size when needed. The menu and result screen use their own fixed size.
The display reads the current maze again after each backend update.

### Time and keys need clear rules

The Pygame clock returns milliseconds. The backend receives seconds.
For example, 50 milliseconds becomes `0.05` seconds.

During pause, arrows choose a menu option instead of moving Pac-Man.
During name entry, text events add letters. The same key can have a different
job on a different screen.

### Bad files must not hide a problem

A bad setting can use a safe default with a warning.
Broken JSON cannot be read and gives an error.
A score read or save error gives visible feedback instead of pretending
that the save worked. Only the backend reads and writes score files.

## 8. What still needs work?

### Your display work with the real backend

1. Agree on the shared API with your teammate. Check positions, directions,
   food sets, ghost flags, status flags, and score methods.
2. Together, connect the real backend in `pac-man.py` inside `connect_backend()`.
   Do not copy the demo rules into display files.
3. Test all screens with real data. Include pause, new games, different maze
   sizes, cheats, loss, victory, name errors, and score read/save errors.
4. Fix any display problems found during that test.

The display has been checked with the demo. That does not prove that the
real backend and display work together yet.

### Backend and shared team work

- Finish and check the real game rules: ghost movement, power, collisions,
  respawn, and level progression. Keep score and remaining lives between levels.
- Check the required first-level seed and later random mazes.
- Decide the timeout rule. The demo stops its timer at zero but does not lose
  the game because of it.
- Confirm what food is needed to finish a level. The subject says all pacgums
  but describes super-pacgums separately. The demo requires both food sets
  to be empty. The team must confirm the intended rule.
- Check the subject's graphics rule. It asks for MiniLibX equivalents for
  graphics functions. Some Pygame tools have no clear direct equivalent.
  We cannot claim this rule is satisfied yet.
- Finish the submission work: full English README, team login names,
  project records, and the required build and platform checks.

The demo's ghosts wander and freeze during power. This is practice behaviour,
not proof of the final required chase and flee rules.
These backend and team tasks are not all your display responsibility.

## 9. What should you learn from this work?

After studying and trying the code, you should be able to explain:

- **Separate jobs:** drawing a score is different from calculating it.
- **Shared data:** two teammates can work separately when they agree on names.
- **Small steps:** build a simple screen before joining the whole game.
- **Coordinates:** turn maze cells into pixels without mixing rows and columns.
- **Game loops:** update, read, draw, show, and handle input many times.
- **Time:** use measured seconds, not the number of pictures drawn, for updates.
- **Safe files:** check settings and report errors without hiding them.
- **Useful checks:** style and type checks help, but you must also use the app.

To practise now, run the demo. Open Instructions, start a game, pause it,
return to the menu, and start again. Then press C and N to check level changes.
On the final level, this opens Victory. Test name entry and Highscores too.
Use a separate score filename in a practice config if you want to keep
existing scores unchanged.
