import pygame
import sys

from .player import Player


class Settings:
    def __init__(self):
        self.cell_size = (80, 80)
        self.player_speed = 10
        self.player_size = (80, 80)
        self.bg_color = (0, 0, 100)
        self.screen_width = 800
        self.screen_height = 800


class PacMan:
    """The main class for pacman game"""
    def __init__(self):
        pygame.init()
        self.clock = pygame.time.Clock()
        self.settings = Settings()

        self.screen = pygame.display.set_mode(
            (self.settings.screen_width, self.settings.screen_height)
        )
        self.screen_rect = self.screen.get_rect()
        pygame.display.set_caption("Pac-Man")

        self.player = Player(self)

    def run_game(self):
        """The main loop of the game"""
        while True:
            self._check_events()
            self.player.update()
            self._update_screen()
            self.clock.tick(60)

    def _check_events(self):
        """Check the events of the game"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            if event.type == pygame.KEYDOWN:
                self._check_keydown_event(event)

    def _check_keydown_event(self, event):
        """Check the keydown events."""
        directions = {
            pygame.K_UP: "moving_up",
            pygame.K_DOWN: "moving_down",
            pygame.K_RIGHT: "moving_right",
            pygame.K_LEFT: "moving_left",
        }

        if event.key == pygame.K_q:
            sys.exit()

        if event.key in directions:
            for direction in directions.values():
                setattr(self.player, direction, False)

            setattr(self.player, directions[event.key], True)

    def _update_screen(self):
        """Update images on the screen and flip to new screen"""
        self.screen.fill(self.settings.bg_color)
        self.player.blitme()

        pygame.display.flip()


if __name__ == "__main__":
    pm = PacMan()
    pm.run_game()
