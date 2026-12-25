"""The main menu with its highscores and instructions pages."""

import pygame

from .common import (
    DARK, ENTER_KEYS, FPS, MUTED, WHITE, YELLOW, draw_centered, font,
    load_background, move_selection,
)


OPTIONS = ("START GAME", "HIGHSCORES", "INSTRUCTIONS", "EXIT")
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


def draw_menu(screen: pygame.Surface, background: pygame.Surface,
              page: str, selected: int, scores: list[tuple[str, int]],
              score_error: str) -> None:
    """Draw one page: "menu", "highscores", or "instructions"."""
    title_font = font(40)
    body_font = font(25)
    screen.blit(background, (0, 0))
    hint = "Esc: back to menu"

    if page == "menu":
        for index, label in enumerate(OPTIONS):
            y = 396 + index * 67
            color = WHITE
            if index == selected:
                color = DARK
                pygame.draw.rect(screen, YELLOW, (262, y - 29, 376, 58),
                                 border_radius=6)
                pygame.draw.polygon(screen, DARK,
                                    [(283, y - 11), (294, y), (283, y + 11)])
            draw_centered(screen, title_font, f"{index + 1}. {label}", y,
                          color)
        hint = "1-4 or Up / Down: choose    Enter: open"

    elif page == "instructions":
        draw_centered(screen, title_font, "INSTRUCTIONS", 365, YELLOW)
        for index, text in enumerate(INSTRUCTIONS):
            draw_centered(screen, body_font, text, 410 + index * 27)

    elif page == "highscores":
        draw_centered(screen, title_font, "HIGHSCORES", 365, YELLOW)
        if score_error or not scores:
            draw_centered(screen, body_font, score_error or "No scores yet",
                          450)
        for rank, (name, score) in enumerate(scores, start=1):
            draw_centered(screen, body_font, f"{rank:2}. {name:10}  {score}",
                          414 + (rank - 1) * 24)

    draw_centered(screen, body_font, hint, 677, MUTED)


def show_menu(scores: list[tuple[str, int]], score_error: str = "") -> bool:
    """Run the menu. Return True to start a game, False to quit."""
    background = load_background()
    screen = pygame.display.get_surface()
    clock = pygame.time.Clock()
    page = "menu"
    selected = 0

    while True:
        draw_menu(screen, background, page, selected, scores, score_error)
        pygame.display.flip()
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type != pygame.KEYDOWN:
                continue
            if event.key == pygame.K_ESCAPE:
                if page == "menu":
                    return False
                page = "menu"
            elif page != "menu":
                continue
            elif event.key in ENTER_KEYS:
                choice = OPTIONS[selected]
                if choice == "START GAME":
                    return True
                if choice == "EXIT":
                    return False
                page = choice.lower()
            else:
                selected = move_selection(event.key, selected, len(OPTIONS))
