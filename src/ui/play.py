"""The game screen: draw the state, send keys to the game, show pause."""

from math import ceil

import pygame

from src.game.game import Game, GameState
from src.game.maze import MazeGrid

from .common import (
    ASSETS, BLACK, DARK, ENTER_KEYS, FPS, WHITE, YELLOW, draw_centered, font,
    move_selection,
)


CELL = 30
MARGIN = 4
HUD_HEIGHT = 88
ARROWS = {
    pygame.K_UP: "up",
    pygame.K_DOWN: "down",
    pygame.K_LEFT: "left",
    pygame.K_RIGHT: "right",
}
PAUSE_OPTIONS = ("CONTINUE", "MAIN MENU", "EXIT")
IMAGE_NAMES = (
    "pacman-right", "pacman-left", "pacman-up", "pacman-down",
    "ghost-red", "ghost-pink", "ghost-blue", "ghost-yellow", "ghost-edible",
)
# wall bit: (start corner, end corner) of the line, in cells
WALL_LINES = {
    1: ((0, 0), (1, 0)),  # north
    2: ((1, 0), (1, 1)),  # east
    4: ((0, 1), (1, 1)),  # south
    8: ((0, 0), (0, 1)),  # west
}


def play(game: Game) -> str:
    """Run one game. Return "end" (won or lost), "menu", or "quit"."""
    clock = pygame.time.Clock()
    images: dict[str, pygame.Surface] = {}
    pause_choice = 0

    while True:
        game.update(clock.tick(FPS) / 1000)
        state = game.state
        if state.game_over or state.won:
            return "end"

        screen = open_window(state.maze)
        if not images:  # Images can only be loaded once a window exists.
            images = load_images()
        draw(screen, state, images, pause_choice)
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type != pygame.KEYDOWN:
                continue
            key = event.key
            if key == pygame.K_q:
                return "quit"
            if key == pygame.K_ESCAPE:
                return "menu"

            if state.paused:
                if key == pygame.K_SPACE:
                    game.toggle_pause()
                elif key in ENTER_KEYS:
                    if PAUSE_OPTIONS[pause_choice] == "CONTINUE":
                        game.toggle_pause()
                    elif PAUSE_OPTIONS[pause_choice] == "MAIN MENU":
                        return "menu"
                    else:
                        return "quit"
                else:
                    pause_choice = move_selection(key, pause_choice,
                                                  len(PAUSE_OPTIONS))
            elif key in ARROWS:
                game.request_direction(ARROWS[key])
            elif key == pygame.K_SPACE:
                pause_choice = 0
                game.toggle_pause()
            elif key == pygame.K_c:
                game.toggle_cheat()
            elif key == pygame.K_n:
                game.complete_level()


def open_window(maze: MazeGrid) -> pygame.Surface:
    """Return the window, resizing it only when the maze size changes."""
    size = (maze.width * CELL + 2 * MARGIN,
            maze.height * CELL + 2 * MARGIN + HUD_HEIGHT)
    screen = pygame.display.get_surface()
    if screen is None or screen.get_size() != size:
        screen = pygame.display.set_mode(size)
    return screen


def load_images() -> dict[str, pygame.Surface]:
    """Load each character image, a little smaller than one cell."""
    size = (CELL - 6, CELL - 6)
    return {
        name: pygame.transform.smoothscale(
            pygame.image.load(str(ASSETS / f"{name}.png")).convert_alpha(),
            size,
        )
        for name in IMAGE_NAMES
    }


def cell_center(x: int, y: int) -> tuple[int, int]:
    """Turn a maze cell into a pixel position on the maze surface."""
    return (MARGIN + x * CELL + CELL // 2, MARGIN + y * CELL + CELL // 2)


def draw(screen: pygame.Surface, state: GameState,
         images: dict[str, pygame.Surface], pause_choice: int) -> None:
    """Draw the HUD on top and the maze below it, back to front."""
    screen.fill(BLACK)
    draw_hud(screen, state)
    maze_area = screen.subsurface(pygame.Rect(
        0, HUD_HEIGHT, screen.get_width(), screen.get_height() - HUD_HEIGHT,
    ))
    draw_maze(maze_area, state.maze)
    draw_characters(maze_area, state, images)
    if state.paused:
        draw_pause(maze_area, pause_choice)


def draw_hud(screen: pygame.Surface, state: GameState) -> None:
    hud_font = font(24)
    seconds = max(0, ceil(state.remaining_time))
    rows = (
        (f"Score: {state.score}", f"Lives: {state.lives}"),
        (f"Level: {state.level}",
         f"Time: {seconds // 60:02d}:{seconds % 60:02d}"),
    )
    for index, (left, right) in enumerate(rows):
        top = 8 + index * 28
        screen.blit(hud_font.render(left, True, WHITE), (8, top))
        image = hud_font.render(right, True, WHITE)
        screen.blit(image, image.get_rect(topright=(screen.get_width() - 8,
                                                    top)))
    if state.cheat_mode:
        text, color = "CHEAT MODE ON  |  N: finish level", YELLOW
    else:
        text, color = "Cheat mode: OFF (C)", WHITE
    screen.blit(hud_font.render(text, True, color), (8, 64))


def draw_maze(screen: pygame.Surface, maze: MazeGrid) -> None:
    for y, row in enumerate(maze.cells):
        for x, cell in enumerate(row):
            left, top = MARGIN + x * CELL, MARGIN + y * CELL
            for bit, (start, end) in WALL_LINES.items():
                if cell & bit:
                    pygame.draw.line(
                        screen, WHITE,
                        (left + start[0] * CELL, top + start[1] * CELL),
                        (left + end[0] * CELL, top + end[1] * CELL),
                        2,
                    )


def draw_characters(screen: pygame.Surface, state: GameState,
                    images: dict[str, pygame.Surface]) -> None:
    """Draw food, then ghosts, then Pac-Man on top."""
    radius = max(1, CELL // 10)
    for x, y in state.pacgums:
        pygame.draw.circle(screen, WHITE, cell_center(x, y), radius)
    for x, y in state.super_pacgums:
        pygame.draw.circle(screen, WHITE, cell_center(x, y), radius * 2)

    for ghost in state.ghosts:
        if not ghost.eaten:
            name = "ghost-edible" if ghost.edible else f"ghost-{ghost.color}"
            image = images[name]
            screen.blit(image, image.get_rect(
                center=cell_center(ghost.x, ghost.y),
            ))

    player = state.player
    image = images[f"pacman-{player.direction}"]
    screen.blit(image, image.get_rect(center=cell_center(player.x, player.y)))


def draw_pause(screen: pygame.Surface, selected: int) -> None:
    """Dim the maze and list the pause choices over it."""
    shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    shade.fill((0, 0, 0, 190))
    screen.blit(shade, (0, 0))

    title_font, body_font = font(36), font(24)
    top = screen.get_height() // 2 - 110
    draw_centered(screen, title_font, "Paused", top, YELLOW)
    for index, label in enumerate(PAUSE_OPTIONS):
        y = top + 55 + index * 45
        color = WHITE
        if index == selected:
            color = DARK
            box = pygame.Rect(0, 0, 250, 36)
            box.center = (screen.get_width() // 2, y)
            pygame.draw.rect(screen, YELLOW, box, border_radius=6)
        draw_centered(screen, body_font, f"{index + 1}. {label}", y, color)
    bottom = top + 55 + len(PAUSE_OPTIONS) * 45
    draw_centered(screen, body_font, "1-3 / Up / Down, Enter", bottom + 10)
    draw_centered(screen, body_font, "Space: continue   Esc: menu",
                  bottom + 40)
