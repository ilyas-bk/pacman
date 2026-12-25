"""The result screen: show the score and type a name to save it."""

import logging

import pygame

from src.game.game import GameState
from src.game.scores import MAX_NAME_LENGTH, HighScores

from .common import (
    DARK, ENTER_KEYS, FPS, YELLOW, draw_centered, font, load_background,
)


def draw_end(screen: pygame.Surface, background: pygame.Surface,
             state: GameState, name: str, message: str) -> None:
    title_font, body_font = font(36), font(24)
    screen.blit(background, (0, 0))
    draw_centered(screen, title_font,
                  "Victory!" if state.won else "Game over", 385, YELLOW)
    draw_centered(screen, body_font, f"Score: {state.score}", 455)
    draw_centered(screen, body_font, f"Level: {state.level}", 495)
    draw_centered(screen, body_font,
                  f"Your name (1-{MAX_NAME_LENGTH} characters)", 540)
    name_box = pygame.Rect(300, 562, 300, 42)
    pygame.draw.rect(screen, DARK, name_box)
    pygame.draw.rect(screen, YELLOW, name_box, width=2)
    draw_centered(screen, body_font, name + "_", 583)
    draw_centered(screen, body_font, message, 625, YELLOW)
    draw_centered(screen, body_font,
                  "Enter: save score and return to menu", 665)
    draw_centered(screen, body_font,
                  "Backspace: delete   Esc: skip saving", 695)


def show_end(state: GameState, scores: HighScores) -> bool:
    """Ask for a name. Return True to go back to the menu, False to quit."""
    background = load_background()
    screen = pygame.display.get_surface()
    clock = pygame.time.Clock()
    name = ""
    message = ""

    pygame.key.start_text_input()
    try:
        while True:
            draw_end(screen, background, state, name, message)
            pygame.display.flip()
            clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False
                if event.type == pygame.TEXTINPUT:
                    typed = "".join(c for c in event.text if c.isprintable())
                    name = (name + typed)[:MAX_NAME_LENGTH]
                    message = ""
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return True
                    if event.key == pygame.K_BACKSPACE:
                        name = name[:-1]
                        message = ""
                    elif event.key in ENTER_KEYS:
                        try:
                            scores.add(name, state.score)
                            return True
                        except ValueError as error:
                            message = str(error)
                        except OSError as error:
                            logging.warning("Could not save score: %s", error)
                            message = "Save failed. Enter: retry."
    finally:
        pygame.key.stop_text_input()
