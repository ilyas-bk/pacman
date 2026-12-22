"""Draw and control the game's menu screens."""

from collections.abc import Sequence
from pathlib import Path

import pygame

MENU_SIZE = (900, 760)
BACKGROUND_PATH = (
    Path(__file__).resolve().parents[2] / "assets" / "menu-background.png"
)

OPTIONS = (
    ("START GAME", "start"),
    ("HIGHSCORES", "highscores"),
    ("INSTRUCTIONS", "instructions"),
    ("EXIT", "exit"),
)

YELLOW = (255, 225, 59)
WHITE = (245, 246, 250)
MUTED = (174, 184, 207)
DARK = (5, 7, 12)

INSTRUCTIONS = (
    "Arrow keys: move Pac-Man",
    "Eat small dots to gain points.",
    "Big dots let you eat ghosts for a short time.",
    "Normal ghosts cost one life. Zero lives: game over.",
    "Clear the food to reach the next level.",
    "Complete all levels to win.",
    "Space: pause / resume    Esc: main menu    Q: quit",
    "C: cheat mode on / off (see the HUD)",
    "N: finish this level (cheat mode must be on)",
)


def draw_centered(screen: pygame.Surface, font: pygame.font.Font,
                  text: str, y: int, color: tuple[int, int, int] = WHITE,
                  ) -> None:
    """Draw text in the middle of the screen."""
    image = font.render(text, True, color)
    image_rect = image.get_rect(center=(MENU_SIZE[0] // 2, y))
    screen.blit(image, image_rect)


def draw_menu(screen: pygame.Surface, background: pygame.Surface,
              selected: int, font: pygame.font.Font,
              body_font: pygame.font.Font, page: str = "menu",
              highscores: Sequence[tuple[str, int]] = (),
              score_error: str = "") -> None:
    """Draw the menu or one of its information pages."""
    screen.blit(background, (0, 0))

    if page == "menu":
        y = 396
        for index, (label, _) in enumerate(OPTIONS):
            color = WHITE
            if index == selected:
                color = DARK
                pygame.draw.rect(screen, YELLOW,
                                 (262, y - 29, 376, 58), border_radius=6)
                pygame.draw.polygon(screen, DARK,
                                    [(283, y - 11), (294, y), (283, y + 11)])
            draw_centered(screen, font, f"{index + 1}. {label}", y, color)
            y += 67
        hint = "1-4 or Up / Down: choose    Enter: open"

    elif page == "instructions":
        draw_centered(screen, font, "INSTRUCTIONS", 365, YELLOW)
        for index, text in enumerate(INSTRUCTIONS):
            draw_centered(screen, body_font, text, 410 + index * 27)
        hint = "Esc: back to menu"

    elif page == "highscores":
        draw_centered(screen, font, "HIGHSCORES", 365, YELLOW)
        if score_error:
            draw_centered(screen, body_font, score_error, 450)
        elif not highscores:
            draw_centered(screen, body_font, "No scores yet", 450)

        for rank, (name, score) in enumerate(highscores[:10], start=1):
            text = f"{rank:2}. {name[:10]:10}  {score}"
            draw_centered(screen, body_font, text, 414 + (rank - 1) * 24)
        hint = "Esc: back to menu"

    else:
        return

    draw_centered(screen, body_font, hint, 677, MUTED)


def show_main_menu(highscores: Sequence[tuple[str, int]] = (),
                   score_error: str = "") -> bool:
    """Return True to start a game, or False to close the app."""
    screen = pygame.display.set_mode(MENU_SIZE)
    pygame.display.set_caption("Pac-Man")
    try:
        background = pygame.image.load(str(BACKGROUND_PATH)).convert()
    except (OSError, pygame.error) as error:
        raise ValueError(f"Could not load menu background: {error}") from error

    font = pygame.font.Font(None, 40)
    body_font = pygame.font.Font(None, 25)
    clock = pygame.time.Clock()
    selected = 0
    page = "menu"
    number_keys = {
        pygame.K_1: 0, pygame.K_KP1: 0,
        pygame.K_2: 1, pygame.K_KP2: 1,
        pygame.K_3: 2, pygame.K_KP3: 2,
        pygame.K_4: 3, pygame.K_KP4: 3,
    }

    while True:
        clock.tick(30)
        draw_menu(screen, background, selected, font, body_font,
                  page, highscores, score_error)
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type != pygame.KEYDOWN:
                continue

            key = event.key
            if key == pygame.K_ESCAPE:
                if page == "menu":
                    return False
                page = "menu"
            elif page != "menu":
                continue
            elif key == pygame.K_UP:
                selected = (selected - 1) % len(OPTIONS)
            elif key == pygame.K_DOWN:
                selected = (selected + 1) % len(OPTIONS)
            elif key in number_keys:
                selected = number_keys[key]
            elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                action = OPTIONS[selected][1]
                if action == "start":
                    return True
                if action == "exit":
                    return False
                page = action
