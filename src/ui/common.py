"""Colours, fonts, images, and key helpers shared by every screen."""

from functools import cache
from pathlib import Path

import pygame


ASSETS = Path(__file__).resolve().parents[2] / "assets"
WINDOW_SIZE = (900, 760)  # Menu and end screen.
FPS = 30

YELLOW = (255, 225, 59)
WHITE = (245, 246, 250)
MUTED = (174, 184, 207)
DARK = (5, 7, 12)
BLACK = (0, 0, 0)

ENTER_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER)
NUMBER_KEYS = (
    (pygame.K_1, pygame.K_KP1),
    (pygame.K_2, pygame.K_KP2),
    (pygame.K_3, pygame.K_KP3),
    (pygame.K_4, pygame.K_KP4),
)


@cache
def font(size: int) -> pygame.font.Font:
    """Return the default font at this size, loading it only once."""
    return pygame.font.Font(None, size)


def load_background() -> pygame.Surface:
    """Open the menu-sized window and return its background image."""
    pygame.display.set_mode(WINDOW_SIZE)
    return pygame.image.load(str(ASSETS / "menu-background.png")).convert()


def draw_centered(screen: pygame.Surface, font: pygame.font.Font, text: str,
                  y: int, color: tuple[int, int, int] = WHITE) -> None:
    image = font.render(text, True, color)
    screen.blit(image, image.get_rect(center=(screen.get_width() // 2, y)))


def move_selection(key: int, selected: int, count: int) -> int:
    """Up/Down cycle through a list of choices; 1-4 jump to one."""
    if key == pygame.K_UP:
        return (selected - 1) % count
    if key == pygame.K_DOWN:
        return (selected + 1) % count
    for index, keys in enumerate(NUMBER_KEYS[:count]):
        if key in keys:
            return index
    return selected
