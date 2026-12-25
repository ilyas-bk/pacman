"""Show the pause menu and collect a name after a win or loss."""

import logging
from typing import Protocol

import pygame

from .menu_display import (
    BACKGROUND_PATH, DARK, MENU_SIZE, WHITE, YELLOW, draw_centered,
)

STATUS_FONT_SIZE = 36
TEXT_COLOR = WHITE
PAUSE_OPTIONS = ("CONTINUE", "MAIN MENU", "EXIT")


class ScreenStatus(Protocol):
    """Tell the display if the game is paused, lost or won."""

    paused: bool
    game_over: bool
    won: bool


class EndState(Protocol):
    """Provide the final score, level and game status."""

    score: int
    level: int

    @property
    def status(self) -> ScreenStatus:
        """Read pause, victory, and game-over flags."""


class ScoreBackend(Protocol):
    """Load scores and save a finished game."""

    def get_highscores(self) -> list[tuple[str, int]]:
        """Return up to ten rows, highest score first."""

    def submit_name(self, name: str, state: EndState) -> None:
        """Save a result or raise ValueError for an invalid name."""


def status_message(status: ScreenStatus) -> tuple[str, str] | None:
    """Return the title and hint. A win or loss takes priority over pause."""
    if status.game_over:
        return "Game over", "Enter to save score"
    if status.won:
        return "Victory!", "Enter to save score"
    if status.paused:
        return "Paused", "Space to continue"
    return None


def draw_status_overlay(screen: pygame.Surface, status: ScreenStatus,
                        title_font: pygame.font.Font,
                        body_font: pygame.font.Font,
                        selected: int = 0) -> None:
    """Dim the maze, then draw the three pause choices over it."""
    if not status.paused or status.game_over or status.won:
        return

    shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    shade.fill((0, 0, 0, 190))
    screen.blit(shade, (0, 0))

    center_x = screen.get_width() // 2
    top = screen.get_height() // 2 - 110
    title = title_font.render("Paused", True, YELLOW)
    screen.blit(title, title.get_rect(center=(center_x, top)))

    y = top + 55
    for index, option in enumerate(PAUSE_OPTIONS):
        color = TEXT_COLOR
        if index == selected:
            color = DARK
            box = pygame.Rect(0, 0, 250, 36)
            box.center = (center_x, y)
            pygame.draw.rect(screen, YELLOW, box, border_radius=6)
        text = f"{index + 1}. {option}"
        image = body_font.render(text, True, color)
        screen.blit(image, image.get_rect(center=(center_x, y)))
        y += 45

    y += 10
    for text in ("1-3 / Up / Down, Enter", "Space: continue   Esc: menu"):
        image = body_font.render(text, True, TEXT_COLOR)
        screen.blit(image, image.get_rect(center=(center_x, y)))
        y += 30


def draw_end_screen(screen: pygame.Surface, background: pygame.Surface,
                    status: ScreenStatus, score: int, level: int,
                    title_font: pygame.font.Font, body_font: pygame.font.Font,
                    player_name: str = "", message: str = "") -> None:
    """Show the result, name box and controls."""
    screen.blit(background, (0, 0))
    title = "Victory!"
    if status.game_over:
        title = "Game over"
    draw_centered(screen, title_font, title, 385, YELLOW)
    draw_centered(screen, body_font, f"Score: {score}", 455)
    draw_centered(screen, body_font, f"Level: {level}", 495)

    draw_centered(screen, body_font, "Your name (1-10 characters)", 540)
    name_box = pygame.Rect(300, 562, 300, 42)
    pygame.draw.rect(screen, DARK, name_box)
    pygame.draw.rect(screen, YELLOW, name_box, width=2)
    draw_centered(screen, body_font, player_name + "_", 583)
    draw_centered(screen, body_font, message, 625, YELLOW)
    save_hint = "Enter: save score and return to menu"
    edit_hint = "Backspace: delete   Esc: skip saving"
    draw_centered(screen, body_font, save_hint, 665)
    draw_centered(screen, body_font, edit_hint, 695)


def show_end_screen(state: EndState, scores_backend: ScoreBackend,
                    title_font: pygame.font.Font, body_font: pygame.font.Font,
                    clock: pygame.time.Clock) -> bool:
    """Read a name after the game. True opens the menu; False quits."""
    screen = pygame.display.set_mode(MENU_SIZE)
    try:
        background = pygame.image.load(str(BACKGROUND_PATH)).convert()
    except (OSError, pygame.error) as error:
        message = f"Could not load end-screen background: {error}"
        raise ValueError(message) from error

    player_name = ""
    message = ""
    name_limit = 10
    pygame.key.start_text_input()
    try:
        while True:
            draw_end_screen(screen, background, state.status,
                            state.score, state.level, title_font, body_font,
                            player_name, message)
            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False

                if event.type == pygame.TEXTINPUT:
                    for character in event.text:
                        if len(player_name) >= name_limit:
                            break
                        if character.isprintable():
                            player_name = player_name + character
                            message = ""

                if event.type != pygame.KEYDOWN:
                    continue
                key = event.key
                if key == pygame.K_ESCAPE:
                    return True
                elif key == pygame.K_BACKSPACE:
                    player_name = player_name[:-1]
                    message = ""
                elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    try:
                        scores_backend.submit_name(player_name, state)
                        return True
                    except ValueError as error:
                        message = str(error)
                    except OSError as error:
                        logging.warning("Could not save score: %s", error)
                        message = "Save failed. Enter: retry."
            clock.tick(30)
    finally:
        pygame.key.stop_text_input()
