"""Pac-Man and the ghosts: where they are and how a ghost picks a move."""

from collections.abc import Collection
from dataclasses import dataclass, field
from enum import StrEnum
from math import inf
from random import Random

from .maze import DIRECTIONS, OPPOSITE, MazeGrid, Position


class GhostMode(StrEnum):
    """The two behaviours the ghosts take turns with."""

    FOLLOWING = "following"
    SCATTERED = "scattered"


@dataclass
class Character:
    """Something that walks the maze and remembers where it started."""

    x: int
    y: int
    direction: str = "right"
    spawn: Position = field(init=False)
    spawn_direction: str = field(init=False)

    def __post_init__(self) -> None:
        self.spawn = (self.x, self.y)
        self.spawn_direction = self.direction

    @property
    def position(self) -> Position:
        return (self.x, self.y)

    def move(self, direction: str) -> None:
        """Take one step. The caller checks that the step is legal."""
        change_x, change_y, _, _ = DIRECTIONS[direction]
        self.direction = direction
        self.x += change_x
        self.y += change_y

    def turn_around(self) -> None:
        self.direction = OPPOSITE[self.direction]

    def reset(self) -> None:
        """Go back to the starting cell and direction."""
        self.x, self.y = self.spawn
        self.direction = self.spawn_direction


@dataclass
class Player(Character):
    """Pac-Man."""


@dataclass
class Ghost(Character):
    """A ghost. ``color`` is red, pink, blue, or yellow."""

    color: str = "red"
    mode: GhostMode = GhostMode.SCATTERED
    edible: bool = False
    eaten: bool = False

    def reset(self) -> None:
        super().reset()
        self.mode = GhostMode.SCATTERED
        self.edible = False
        self.eaten = False

    def choose_direction(
            self,
            maze: MazeGrid,
            distances: dict[Position, int],
            rng: Random,
            blocked: Collection[Position] = (),
    ) -> str | None:
        """Pick one legal step, or None when the ghost is stuck.

        ``distances`` holds each cell's distance from the player and
        ``blocked`` holds the cells of other ghosts. A ghost only turns back
        at a dead end. Edible ghosts run away, following ghosts chase the
        player, and scattered ghosts wander at random.
        """
        moves = [move for move in maze.available_moves(self.position)
                 if move[1] not in blocked]
        forward = [move for move in moves
                   if move[0] != OPPOSITE[self.direction]]
        choices = forward or moves
        if not choices:
            return None

        if self.edible:
            farthest = max(distances.get(cell, -1) for _, cell in choices)
            choices = [move for move in choices
                       if distances.get(move[1], -1) == farthest]
        elif self.mode is GhostMode.FOLLOWING:
            closest = min(distances.get(cell, inf) for _, cell in choices)
            choices = [move for move in choices
                       if distances.get(move[1], inf) == closest]
        return rng.choice(choices)[0]
