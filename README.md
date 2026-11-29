# Pac-Man — current display work

Run the playable temporary game with `make demo`.
The final `make run` still needs the real backend connection in `pac-man.py`.
The subject's exact MLX graphics-rule check is also still open.

## Short display guides

There is one guide per file in `src/display`. Read only the file you need.
Each guide explains the job, functions, harder steps, and a small example.

1. [main_despaly.py — how the screens work together](expl/main_despaly.md)
2. [menu_display.py — menu, help, and scores](expl/menu_display.md)
3. [maze_display.py — wall drawing](expl/maze_display.md)
4. [game_display.py — food and character drawing](expl/game_display.md)
5. [hud_display.py — score, lives, time, and cheat text](expl/hud_display.md)
6. [status_display.py — pause, results, and name entry](expl/status_display.md)
7. [maze.py — maze data and wall checks](expl/maze.md)
8. [config.py — reading safe settings](expl/config.md)

The empty [__init__.py marker](expl/__init__.md) has a very short note too.
