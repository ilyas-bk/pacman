"""Show backend values without calculating score or applying game rules."""

from math import ceil
from typing import Protocol

import pygame


HUD_HEIGHT = 88
HUD_FONT_SIZE = 24
HUD_PADDING = 8
TEXT_COLOR = (255, 255, 255)


class HudState(Protocol):
    """Game information and the cheat flag supplied by the backend."""

    score: int
    lives: int
    level: int
    remaining_time: float
    cheat_mode: bool


def format_time(remaining_time: float) -> str:
    """Show remaining seconds as minutes:seconds, rounding up for display."""
    seconds = max(0, ceil(remaining_time))
    minutes, seconds = divmod(seconds, 60)
    return f"{minutes:02d}:{seconds:02d}"


def draw_hud(
        screen: pygame.Surface,
        state: HudState,
        font: pygame.font.Font,
) -> None:
    """Draw game values and cheat mode without changing the state."""
    rows = (
        (f"Score: {state.score}", f"Lives: {state.lives}"),
        (f"Level: {state.level}",
         f"Time: {format_time(state.remaining_time)}"),
    )
    for row_index, (left_text, right_text) in enumerate(rows):
        top = HUD_PADDING + row_index * 28
        left_image = font.render(left_text, True, TEXT_COLOR)
        right_image = font.render(right_text, True, TEXT_COLOR)
        screen.blit(left_image, (HUD_PADDING, top))
        screen.blit(right_image, right_image.get_rect(
            topright=(screen.get_width() - HUD_PADDING, top),
        ))

    cheat_text = "Cheat mode: OFF (C)"
    cheat_color = TEXT_COLOR
    if state.cheat_mode:
        cheat_text = "CHEAT MODE ON  |  N: finish level"
        cheat_color = (255, 225, 59)
    cheat_image = font.render(cheat_text, True, cheat_color)
    screen.blit(cheat_image, (HUD_PADDING, HUD_PADDING + 56))
