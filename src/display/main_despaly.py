"""Start the menu, draw the game, and send keys to the backend."""

import logging
import pygame

from src.common.backend_api import BackendConnection, GameBackend

from .game_display import draw_game_objects, load_images
from .hud_display import HUD_FONT_SIZE, HUD_HEIGHT, draw_hud
from .maze_display import draw_maze
from .menu_display import show_main_menu
from .reaction_display import ReactionDisplay
from .status_display import (
    STATUS_FONT_SIZE, draw_status_overlay, show_end_screen,
)


def des_main(config: dict[str, object], connection: BackendConnection) -> None:
    """Open the menu and send player actions to the supplied backend."""
    pygame.init()
    try:
        while True:
            # Read again after each game, so the menu shows the new scores.
            scores = []
            score_error = ""
            try:
                scores = connection.get_highscores()
            except (OSError, UnicodeError, ValueError) as error:
                logging.warning("Could not load scores: %s", error)
                score_error = "Could not load scores. Check the score file."
            if not show_main_menu(scores, score_error):
                break
            backend = connection.start_game(config)
            return_to_menu = _play_game(backend, connection)
            if not return_to_menu:
                break
    finally:
        pygame.quit()


def _play_game(backend: GameBackend,
               scores_backend: BackendConnection) -> bool:
    """Draw one game; return True for the menu, False to quit."""
    cell_size = 30
    margin = 4

    # 1. Prepare fonts and remember the window settings.
    hud_font = pygame.font.Font(None, HUD_FONT_SIZE)
    status_font = pygame.font.Font(None, STATUS_FONT_SIZE)
    window_size = None
    pause_choice = 0
    images = None
    reactions = ReactionDisplay(backend.state)
    clock = pygame.time.Clock()
    # 2. Update, draw, and read keys until we leave the game.
    while True:
        elapsed_ms = clock.tick(20)
        elapsed_seconds = elapsed_ms / 1000
        if not backend.state.status.game_over:
            backend.update(elapsed_seconds)
        state = backend.state
        reactions.update(state, elapsed_ms)
        current_maze = backend.maze
        screen_width = current_maze.width * cell_size + 2 * margin
        maze_height = current_maze.height * cell_size + 2 * margin
        screen_height = maze_height + HUD_HEIGHT

        # Show the broken heart even when the last life is lost.
        if state.status.won or (state.status.game_over and
                                reactions.remaining_ms == 0):
            return show_end_screen(state, scores_backend,
                                   status_font, hud_font, clock)

        # Resize only when the current maze needs a different window.
        if window_size != (screen_width, screen_height):
            screen = pygame.display.set_mode((screen_width, screen_height))
            maze_screen = screen.subsurface(
                pygame.Rect(0, HUD_HEIGHT, screen_width, maze_height),
            )
            window_size = (screen_width, screen_height)

        if images is None:
            images = load_images(cell_size)

        # Draw the game from back to front.
        screen.fill((0, 0, 0))
        draw_hud(screen, state, hud_font)
        reactions.draw(screen)
        draw_maze(maze_screen, current_maze, cell_size, margin)
        draw_game_objects(maze_screen, state, images, cell_size, margin)
        draw_status_overlay(maze_screen, state.status,
                            status_font, hud_font, pause_choice)
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            elif event.type == pygame.KEYDOWN:
                key = event.key
                state = backend.state
                if state.status.game_over or state.status.won:
                    continue

                if key == pygame.K_q:
                    return False
                elif key == pygame.K_ESCAPE:
                    return True

                elif state.status.paused:
                    if key == pygame.K_SPACE:
                        backend.toggle_pause()
                    elif key == pygame.K_UP:
                        pause_choice = pause_choice - 1
                        if pause_choice < 0:
                            pause_choice = 2
                    elif key == pygame.K_DOWN:
                        pause_choice = pause_choice + 1
                        if pause_choice > 2:
                            pause_choice = 0
                    elif key == pygame.K_1 or key == pygame.K_KP1:
                        pause_choice = 0
                    elif key == pygame.K_2 or key == pygame.K_KP2:
                        pause_choice = 1
                    elif key == pygame.K_3 or key == pygame.K_KP3:
                        pause_choice = 2
                    elif key == pygame.K_RETURN or key == pygame.K_KP_ENTER:
                        if pause_choice == 0:
                            backend.toggle_pause()
                        elif pause_choice == 1:
                            return True
                        elif pause_choice == 2:
                            return False

                # Only send game controls while the game is playing.
                else:
                    if key == pygame.K_UP:
                        backend.request_direction("up")
                    elif key == pygame.K_DOWN:
                        backend.request_direction("down")
                    elif key == pygame.K_LEFT:
                        backend.request_direction("left")
                    elif key == pygame.K_RIGHT:
                        backend.request_direction("right")
                    elif key == pygame.K_SPACE:
                        pause_choice = 0
                        backend.toggle_pause()
                    elif key == pygame.K_c:
                        backend.request_cheat("toggle_mode")
                    elif key == pygame.K_n:
                        if state.cheat_mode:
                            backend.request_cheat("complete_level")
