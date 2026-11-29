# hud_display.py — draw game information

[Open the code](../src/display/hud_display.py)

## 1. Its job

HUD means the information area at the top of the game. This file shows score,
lives, level, remaining time, and cheat mode.

`_play_game()` calls `draw_hud(screen, state, font)` every frame.
It needs a drawing surface, current backend data, and a font for the text.
`HudState` lists the five values the backend must provide.

## 2. Its functions

### `format_time(remaining_time)`

Turn seconds into minutes:seconds. It changes the visible text only.
It does not change the backend timer.

### `draw_hud(screen, state, font)`

Draw three rows:

1. Score on the left, lives on the right.
2. Level on the left, time on the right.
3. Cheat mode below them.

Cheat text is yellow when on. It uses `state.cheat_mode`, not a local guess
that pressing C worked.

## 3. Code worth understanding

```python
seconds = max(0, ceil(remaining_time))
minutes, seconds = divmod(seconds, 60)
return f"{minutes:02d}:{seconds:02d}"
```

- `ceil()` rounds up. For example, 60.1 becomes 61.
- `max(0, ...)` stops the shown time going below zero.
- `divmod()` splits the total into minutes and seconds left over.
- `:02d` uses two digits, so 1 appears as `01`.

`font.render()` makes a text picture. `screen.blit()` places that picture.
`topright` puts the right text against the right edge.

The main layout settings are:

- `HUD_HEIGHT = 88`: height of this area in pixels.
- `HUD_FONT_SIZE = 24`: font size.
- `HUD_PADDING = 8`: space from the edge.

The game loop uses the same height to start the maze below the HUD.

## 4. Small example

```python
format_time(61.0)  # "01:01"
format_time(0.1)   # "00:01"
format_time(-2.0)  # "00:00"
```

If the backend changes lives from 3 to 2, the next frame shows 2.
The HUD does not decide why the life was lost.
