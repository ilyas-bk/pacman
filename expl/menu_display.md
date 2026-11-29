# menu_display.py — menu, instructions, and highscores

[Open the code](../src/display/menu_display.py)

## 1. Its job

Show the main menu and its two information pages. Read the menu keys.
It receives score rows from the backend. It does not read score files.

`des_main()` calls `show_main_menu(highscores, score_error)`.
The result is `True` to start a game or `False` to close the app.

## 2. Its functions

- `draw_centered(...)`: turn text into a picture and put it in the middle
  of the fixed-size menu window.
- `draw_menu(...)`: draw one page. It does not read keys or change pages.
- `show_main_menu(...)`: open the window, load the background and fonts,
  then draw and read keys until the player starts or exits.

`MENU_SIZE` is 900 by 760 pixels. `OPTIONS` holds the four menu choices.
`INSTRUCTIONS` holds the help lines. The color values control the background
text, yellow selection, and footer hints.

## 3. Code worth understanding

### A label and an action are different

```python
option = OPTIONS[selected]
label = option[0]
action = option[1]
```

One pair is `("START GAME", "start")`.
`label` is what the player reads. `action` tells the code what to do.
Changing the label alone does not change the action.

### Choosing and opening

`selected` starts at 0 because Python counts list positions from zero.
Up/Down or 1-4 changes the choice. Enter opens it.
If Up goes below 0, select the last choice. If Down passes the last choice,
select 0. These direct checks let the selection go around the menu.

`page` is `"menu"`, `"instructions"`, or `"highscores"`.
Esc returns from an information page. On the main menu, Esc closes the app.

### Scores and drawing

`highscores[:10]` keeps at most ten rows for drawing.
The backend must already sort them. `score_error` is shown if loading failed.
No rows gives “No scores yet”.

The background is loaded once per menu opening. The code then draws the
current page and calls `pygame.display.flip()` to show it.

## 4. Small example

Press 3, then Enter:

```text
selected = 2 -> action = "instructions" -> page = "instructions"
```

Press Esc to return to the menu. Choice 3 stays selected.
No game is started just because a number was pressed.
