"""Tie the screens together: menu, then game, then result, and repeat."""

import logging

import pygame

from src.config import Config
from src.game.game import Game
from src.game.scores import HighScores

from .end import show_end
from .menu import show_menu
from .play import play


def run(config: Config) -> None:
    """Open the window and loop through the screens until the player quits."""
    scores = HighScores(config["highscore_filename"])
    pygame.init()
    pygame.display.set_caption("Pac-Man")
    try:
        while True:
            # Read the scores again each time, so the menu shows new ones.
            rows: list[tuple[str, int]] = []
            error = ""
            try:
                rows = scores.load()
            except (OSError, UnicodeError, ValueError) as problem:
                logging.warning("Could not load scores: %s", problem)
                error = "Could not load scores. Check the score file."

            if not show_menu(rows, error):
                return
            game = Game(config)
            result = play(game)
            if result == "quit":
                return
            if result == "end" and not show_end(game.state, scores):
                return
    finally:
        pygame.quit()
