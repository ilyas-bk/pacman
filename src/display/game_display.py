"""Load character images and draw the positions supplied by the backend."""

from collections.abc import Iterable
from pathlib import Path
from typing import Protocol

import pygame


ASSET_DIRECTORY = Path(__file__).resolve().parents[2] / "assets"
IMAGE_FILES = {
    "pacman-right": "pacman-right.png",
    "pacman-left": "pacman-left.png",
    "pacman-closed": "pacman-closed.png",
    "ghost-red": "ghost-red.png",
    "ghost-pink": "ghost-pink.png",
    "ghost-blue": "ghost-blue.png",
    "ghost-yellow": "ghost-yellow.png",
    "ghost-edible": "ghost-edible.png",
}
GHOST_IMAGE_KEYS = {
    (255, 0, 0): "ghost-red",
    (255, 105, 180): "ghost-pink",
    (0, 255, 255): "ghost-blue",
    (255, 165, 0): "ghost-yellow",
}
FOOD_COLOR = (255, 255, 255)


class PlayerSprite(Protocol):
    """Player values read by the renderer, independent of the backend."""

    x: int
    y: int
    direction: str


class GhostSprite(Protocol):
    """Ghost appearance and location supplied by the backend."""

    x: int
    y: int
    color: tuple[int, int, int]
    edible: bool
    eaten: bool


class GameObjectState(Protocol):
    """Read character and food data without choosing any game rules."""

    @property
    def player(self) -> PlayerSprite: ...

    @property
    def ghosts(self) -> Iterable[GhostSprite]: ...

    pacgums: set[tuple[int, int]]
    super_pacgums: set[tuple[int, int]]


def load_images(cell_size: int) -> dict[str, pygame.Surface]:
    """Load images once, after opening the window, leaving room for walls."""
    image_size = max(1, cell_size - 6)
    images = {}
    for key, filename in IMAGE_FILES.items():
        original = pygame.image.load(str(ASSET_DIRECTORY / filename))
        images[key] = pygame.transform.smoothscale(
            original.convert_alpha(), (image_size, image_size),
        )

    # The supplied Pac-Man images face left and right. Rotate for up and down.
    images["pacman-up"] = pygame.transform.rotate(images["pacman-right"], 90)
    images["pacman-down"] = pygame.transform.rotate(
        images["pacman-right"], -90,
    )
    return images


def cell_center(
        x: int, y: int, cell_size: int, margin: int,
) -> tuple[int, int]:
    """Convert a maze cell into its center position on the screen."""
    return (
        margin + x * cell_size + cell_size // 2,
        margin + y * cell_size + cell_size // 2,
    )


def draw_pacgums(
        screen: pygame.Surface,
        positions: Iterable[tuple[int, int]],
        cell_size: int,
        margin: int,
        radius: int,
) -> None:
    """Draw food at the cell positions supplied by the backend."""
    for x, y in positions:
        pygame.draw.circle(
            screen, FOOD_COLOR, cell_center(x, y, cell_size, margin), radius,
        )


def draw_game_objects(
        screen: pygame.Surface,
        state: GameObjectState,
        images: dict[str, pygame.Surface],
        cell_size: int,
        margin: int = 0,
) -> None:
    """Draw a game state without moving characters or changing game rules.

    The state supplies player, ghosts, pacgums, and super_pacgums values.
    """
    food_radius = max(1, cell_size // 10)
    draw_pacgums(
        screen, state.pacgums, cell_size, margin, food_radius,
    )
    draw_pacgums(
        screen, state.super_pacgums, cell_size, margin, food_radius * 2,
    )

    for ghost in state.ghosts:
        if ghost.eaten:
            continue
        key = "ghost-edible"
        if not ghost.edible:
            key = GHOST_IMAGE_KEYS.get(ghost.color, "ghost-red")
        image = images[key]
        center = cell_center(ghost.x, ghost.y, cell_size, margin)
        screen.blit(image, image.get_rect(center=center))

    player_key = "pacman-" + state.player.direction
    player_image = images.get(player_key, images["pacman-closed"])
    center = cell_center(state.player.x, state.player.y, cell_size, margin)
    screen.blit(player_image, player_image.get_rect(center=center))
