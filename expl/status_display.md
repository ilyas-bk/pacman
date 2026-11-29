# status_display.py — pause, results, and name entry

[Open the code](../src/display/status_display.py)

## 1. Its job

Draw Pause, Victory, and Game Over. After a game, collect a name and ask the
backend to save the result. It does not write the score file itself.

`_play_game()` calls these screens. This file reuses the menu background,
colors, and `draw_centered()` helper.

## 2. Its functions

- `status_message(status)`: give a short title and hint for an ended or paused
  state. It is a helper; the live screens below do not call it.
- `draw_status_overlay(...)`: darken the maze and draw the three pause choices.
  The HUD stays visible above the maze. The game loop handles pause keys.
- `draw_end_screen(...)`: draw the result, score, level, name box, and message.
  It draws only; it does not wait for keys.
- `show_end_screen(...)`: run name entry, send a name to the backend, and wait
  for save, skip, or close.

The `Protocol` classes list the required backend data:
`ScreenStatus` has the pause/win/loss flags; `EndState` has the result data;
`ScoreBackend` lists `get_highscores()` and `submit_name(name, state)`
for loading and saving scores.

## 3. Code worth understanding

### The dark pause layer

A new `shade` picture is filled with `(0, 0, 0, 190)`.
The first three numbers mean black. The last controls how solid it is.
The maze can still be seen through it. Text and choices are drawn on top.

### Typing and saving

`TEXTINPUT` gives typed text in `event.text`. Printable characters are added
to `player_name` until it has ten characters. That only limits the box size;
the backend still checks which names are allowed.

```python
player_name = player_name[:-1]
```

This is Backspace: keep everything except the last character.

Enter calls `scores_backend.submit_name(player_name, state)`.
A bad-name `ValueError` is shown in `message`. A file `OSError` shows a retry
message. The name stays in the box so the player can try again.

A successful save or Esc returns `True` for the menu.
Window close returns `False` to quit. Q, C, and N are name letters here,
not game controls. `finally` always stops text input when leaving the screen.

## 4. Small example

Type `Bad_` and press Enter. The demo backend rejects the underscore.
The display shows its message. Press Backspace to make `Bad`.
Press Enter again. If saving succeeds, the menu opens.
