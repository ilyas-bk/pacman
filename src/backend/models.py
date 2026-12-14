"""Game objects owned by the real Pac-Man backend.

The display only reads these values. Movement, ghost choices, and every
other game rule live in ``backend.py``.
"""

from collections.abc import Collection
from dataclasses import dataclass, field
from enum import StrEnum
from random import Random

from src.display.maze import DIRECTIONS, MazeGrid


Position = tuple[int, int]

OPPOSITE_DIRECTIONS = {
    "up": "down",
    "right": "left",
    "down": "up",
    "left": "right",
}


class GhostMode(StrEnum):
    """The two behaviours a ghost alternates between."""

    FOLLOWING = "following"
    SCATTERED = "scattered"


@dataclass
class Player:
    """Pac-Man's current cell, facing, and starting point."""

    x: int
    y: int
    direction: str = "right"
    spawn: Position | None = None
    spawn_direction: str | None = None

    def __post_init__(self) -> None:
        if self.spawn is None:
            self.spawn = (self.x, self.y)
        if self.spawn_direction is None:
            self.spawn_direction = self.direction

    @property
    def position(self) -> Position:
        """Return the player's cell as ``(x, y)``."""
        return (self.x, self.y)

    def reset(self) -> None:
        """Put Pac-Man back at the start of the level."""
        if self.spawn is not None:
            self.x, self.y = self.spawn
        if self.spawn_direction is not None:
            self.direction = self.spawn_direction


@dataclass
class Ghost:
    """A ghost's cell, behaviour, and frightened or eaten flags."""

    x: int
    y: int
    color: tuple[int, int, int]
    mode: GhostMode = GhostMode.SCATTERED
    direction: str = "left"
    edible: bool = False
    eaten: bool = False
    spawn: Position | None = None
    spawn_direction: str = "left"

    def __post_init__(self) -> None:
        if self.spawn is None:
            self.spawn = (self.x, self.y)

    @property
    def position(self) -> Position:
        """Return the ghost's cell as ``(x, y)``."""
        return (self.x, self.y)

    def reset(self) -> None:
        """Return a ghost to its starting cell and normal behaviour."""
        self.respawn()
        self.mode = GhostMode.SCATTERED
        self.direction = self.spawn_direction

    def respawn(self) -> None:
        """Move an eaten ghost back to its starting cell."""
        if self.spawn is not None:
            self.x, self.y = self.spawn
        self.edible = False
        self.eaten = False

    def choose_direction(
            self,
            maze: MazeGrid,
            distances: dict[Position, int],
            rng: Random,
            blocked: Collection[Position] = (),
    ) -> str | None:
        """Pick one legal step for this ghost.

        Following ghosts move toward the player using the supplied distance
        map. Scattered ghosts choose a random passage. Edible ghosts run in
        the opposite direction, away from the player. A ghost turns back only
        when it reaches a dead end. Cells in ``blocked`` belong to other
        ghosts and are never chosen, so two ghosts cannot share a cell.
        """
        moves = maze.available_moves(self.position)
        if not moves:
            return None

        blocked_cells = set(blocked)
        reverse = OPPOSITE_DIRECTIONS.get(self.direction)
        forward = [move for move in moves if move[0] != reverse]
        choices = _unblocked(forward, blocked_cells)
        if not choices:
            choices = _unblocked(moves, blocked_cells)
        if not choices:
            return None

        if self.edible:
            return _random_choice(_farthest(choices, distances), rng)
        if self.mode is GhostMode.FOLLOWING:
            nearest = _nearest(choices, distances)
            if nearest:
                return _random_choice(nearest, rng)
        return _random_choice(choices, rng)


def _unblocked(
        moves: list[tuple[str, Position]],
        blocked: set[Position],
) -> list[tuple[str, Position]]:
    """Keep only moves whose destination cell is free."""
    return [move for move in moves if move[1] not in blocked]


def _nearest(
        moves: list[tuple[str, Position]],
        distances: dict[Position, int],
) -> list[tuple[str, Position]]:
    """Keep the moves that reach the cells closest to the player."""
    reachable = [move for move in moves if move[1] in distances]
    if not reachable:
        return []
    best = min(distances[move[1]] for move in reachable)
    return [move for move in reachable if distances[move[1]] == best]


def _farthest(
        moves: list[tuple[str, Position]],
        distances: dict[Position, int],
) -> list[tuple[str, Position]]:
    """Keep the moves that reach the cells farthest from the player."""
    best = max(_distance(move[1], distances) for move in moves)
    return [move for move in moves if _distance(move[1], distances) == best]


def _distance(position: Position, distances: dict[Position, int]) -> int:
    """Return a distance, treating unreachable cells as far away."""
    return distances.get(position, -1)


def _random_choice(
        moves: list[tuple[str, Position]],
        rng: Random,
) -> str:
    """Choose the direction of one random move."""
    return rng.choice(moves)[0]


@dataclass
class GameStatus:
    """Screen and result flags for the current game."""

    screen: str = "playing"
    paused: bool = False
    game_over: bool = False
    won: bool = False
    level_complete: bool = False


@dataclass
class GameState:
    """Everything the display reads for the current level."""

    maze: list[list[int]]
    player: Player
    ghosts: list[Ghost]
    pacgums: set[Position]
    super_pacgums: set[Position]
    score: int = 0
    lives: int = 3
    level: int = 1
    remaining_time: float = 90.0
    status: GameStatus = field(default_factory=GameStatus)
    power_time_remaining: float = 0.0
    cheat_mode: bool = False


def first_open_direction(maze: MazeGrid, position: Position) -> str:
    """Return a legal starting direction, or ``right`` if there is none."""
    for direction in DIRECTIONS:
        if maze.can_move(position, direction):
            return direction
    return "right"
