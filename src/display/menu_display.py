"""Draw the menu and read the player's keys. No game rules live here."""

from collections.abc import Sequence
from pathlib import Path

import pygame


# SETTINGS: change the menu text and colours here.
MENU_SIZE = (900, 760)
BACKGROUND_PATH = (Path(__file__).resolve().parents[2]
                   / "assets" / "menu-background.png")

# Each pair contains: (text on screen, action when Enter is pressed).
OPTIONS = (
    ("START GAME", "start"),
    ("HIGHSCORES", "highscores"),
    ("INSTRUCTIONS", "instructions"),
    ("EXIT", "exit"),
)

YELLOW = (255, 225, 59)
WHITE = (245, 246, 250)
MUTED = (174, 184, 207)  # Softer text for keyboard hints.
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
    """Turn text into an image, then put it in the middle of the window."""
    image = font.render(text, True, color)
    text_box = image.get_rect()
    text_box.center = (MENU_SIZE[0] // 2, y)
    screen.blit(image, text_box)


def draw_menu(screen: pygame.Surface, background: pygame.Surface,
              selected: int, font: pygame.font.Font,
              body_font: pygame.font.Font, page: str = "menu",
              highscores: Sequence[tuple[str, int]] = (),
              score_error: str = "") -> None:
    """Draw one screen. This function does not read keys or change pages."""
    screen.blit(background, (0, 0))

    if page == "menu":
        y = 396  # Height of the first choice.
        for index in range(len(OPTIONS)):
            option = OPTIONS[index]
            label = option[0]
            color = WHITE
            if index == selected:
                color = DARK
                pygame.draw.rect(screen, YELLOW,
                                 (262, y - 29, 376, 58), border_radius=6)
                pygame.draw.polygon(screen, DARK,
                                    [(283, y - 11), (294, y), (283, y + 11)])
            text = f"{index + 1}. {label}"
            draw_centered(screen, font, text, y, color)
            y += 67  # Space before the next choice.
        hint = "1-4 or Up / Down: choose    Enter: open"

    elif page == "instructions":
        draw_centered(screen, font, "INSTRUCTIONS", 365, YELLOW)
        y = 410
        for text in INSTRUCTIONS:
            draw_centered(screen, body_font, text, y)
            y += 27
        hint = "Esc: back to menu"

    elif page == "highscores":
        draw_centered(screen, font, "HIGHSCORES", 365, YELLOW)
        if score_error:
            draw_centered(screen, body_font, score_error, 450)
        elif not highscores:
            draw_centered(screen, body_font, "No scores yet", 450)
        y = 414
        rank = 1
        for row in highscores[:10]:  # Show only the first ten scores.
            name = row[0]
            score = row[1]
            # Pad short names with spaces to keep the score rows lined up.
            text = f"{rank:2}. {name[:10]:10}  {score}"
            draw_centered(screen, body_font, text, y)
            y += 24
            rank += 1
        hint = "Esc: back to menu"

    else:
        return

    draw_centered(screen, body_font, hint, 677, MUTED)


def show_main_menu(highscores: Sequence[tuple[str, int]] = (),
                   score_error: str = "") -> bool:
    """Return True to start a game, or False to close the app."""
    # 1. Open the window. Load the image and fonts only once.
    screen = pygame.display.set_mode(MENU_SIZE)
    pygame.display.set_caption("Pac-Man")
    try:
        background = pygame.image.load(str(BACKGROUND_PATH)).convert()
    except (OSError, pygame.error) as error:
        raise ValueError(f"Could not load menu background: {error}") from error
    font = pygame.font.Font(None, 40)
    body_font = pygame.font.Font(None, 25)
    clock = pygame.time.Clock()
    selected = 0  # Start with the first choice.
    page = "menu"

    while True:
        # 2. Draw the current page, up to 30 times each second.
        clock.tick(30)
        draw_menu(screen, background, selected, font, body_font,
                  page, highscores, score_error)
        pygame.display.flip()

        # 3. Read what the player did.
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            elif event.type == pygame.KEYDOWN:
                key = event.key

                # Esc closes the menu, or comes back from a help page.
                if key == pygame.K_ESCAPE:
                    if page == "menu":
                        return False
                    else:
                        page = "menu"

                # All other keys only work on the main menu.
                elif page == "menu":
                    if key == pygame.K_UP:
                        selected = selected - 1
                        if selected < 0:
                            selected = len(OPTIONS) - 1

                    elif key == pygame.K_DOWN:
                        selected = selected + 1
                        if selected == len(OPTIONS):
                            selected = 0

                    # Python counts from 0: choice 1 has index 0.
                    # K_KP1 means the 1 key on the number pad.
                    elif key == pygame.K_1 or key == pygame.K_KP1:
                        selected = 0
                    elif key == pygame.K_2 or key == pygame.K_KP2:
                        selected = 1
                    elif key == pygame.K_3 or key == pygame.K_KP3:
                        selected = 2
                    elif key == pygame.K_4 or key == pygame.K_KP4:
                        selected = 3

                    # Enter opens the selected choice.
                    elif key == pygame.K_RETURN or key == pygame.K_KP_ENTER:
                        option = OPTIONS[selected]
                        action = option[1]
                        if action == "start":
                            return True
                        elif action == "exit":
                            return False
                        else:
                            page = action
