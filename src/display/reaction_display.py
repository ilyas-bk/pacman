"""Show a short reaction above the maze after a ghost collision."""

import pygame

from src.common.backend_api import DisplayState
from .game_display import ASSET_DIRECTORY


def eaten_ghosts(state: DisplayState) -> set[tuple[int, int, int]]:
    """Remember eaten ghosts by color so each one triggers the face once."""
    colors = set()
    for ghost in state.ghosts:
        if ghost.eaten:
            colors.add(ghost.color)
    return colors


class ReactionDisplay:
    """Show the latest reaction for one second without stopping play."""

    def __init__(self, state: DisplayState) -> None:
        """Load both pictures once and trim the white margins."""
        heart = pygame.image.load(str(ASSET_DIRECTORY / "broken-heart.png"))
        face = pygame.image.load(str(ASSET_DIRECTORY / "spooky-face.png"))
        heart = heart.subsurface((260, 274, 480, 480))
        face = face.subsurface((30, 109, 438, 438))
        self.heart = pygame.transform.smoothscale(heart, (40, 40))
        self.face = pygame.transform.smoothscale(face, (40, 40))
        self.image = self.heart
        self.remaining_ms = 0
        self.lives = state.lives
        self.eaten = eaten_ghosts(state)

    def update(self, state: DisplayState, elapsed_ms: int) -> None:
        """Compare the current lives and ghosts with the previous frame."""
        self.remaining_ms = max(0, self.remaining_ms - elapsed_ms)
        eaten = eaten_ghosts(state)
        if state.lives < self.lives:
            self.image = self.heart
            self.remaining_ms = 1000
        elif eaten.difference(self.eaten):
            self.image = self.face
            self.remaining_ms = 1000
        self.lives = state.lives
        self.eaten = eaten

    def draw(self, screen: pygame.Surface) -> None:
        """Place the picture between the score and lives in the HUD."""
        if self.remaining_ms == 0:
            return
        center = (screen.get_width() // 2, 32)
        pygame.draw.circle(screen, (255, 255, 255), center, 29)
        screen.blit(self.image, self.image.get_rect(center=center))
