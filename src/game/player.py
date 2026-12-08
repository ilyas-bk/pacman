
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .game import PacMan
import pygame


class Player:
    """A class to manage the player"""

    def __init__(self, game: "PacMan"):
        self.screen = game.screen
        self.screen_rect = game.screen.get_rect()
        self.settings = game.settings

        self.image = pygame.image.load("assets/pacman.bmp")
        self.image = pygame.transform.scale(self.image, self.settings.player_size)
        self.rect = self.image.get_rect()
        self.rotated_image = self.image

        self.rect.center = self.screen_rect.center

        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

        self.moving_down = False
        self.moving_up = False
        self.moving_right = False
        self.moving_left = False

    def update(self):
        """Update the player's position based on the movement"""
        if self.moving_down and self.rect.bottom < self.screen_rect.bottom:
            self.image = pygame.transform.rotate(self.rotated_image, -90)
            self.y += self.settings.player_speed
        if self.moving_up and self.rect.top > 0:
            self.image = pygame.transform.rotate(self.rotated_image, 90)
            self.y -= self.settings.player_speed
        if self.moving_right and self.rect.right < self.screen_rect.right:
            self.image = pygame.transform.rotate(self.rotated_image, 0)
            self.x += self.settings.player_speed
        if self.moving_left and self.rect.left > 0:
            self.image = pygame.transform.rotate(self.rotated_image, 180)
            self.x -= self.settings.player_speed

        self.rect.y = self.y
        self.rect.x = self.x

    def blitme(self) -> None:
        """Draw the player and it's current location"""
        self.screen.blit(self.image, self.rect)

