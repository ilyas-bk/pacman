"""Temporary sample game data for building the display.

This file only creates a sample state. It does not move characters or apply
Pac-Man rules. Replace this temporary data with the real backend interface
when the team shares it.
"""

from dataclasses import dataclass, field
from random import Random

from src.display.maze import MazeGrid, generate_maze


@dataclass
class BackendTestPosition:
    """Sample player location, measured in maze cells."""

    x: int
    y: int
    direction: str = "right"


@dataclass
class BackendTestGhost:
    """Sample ghost location and display values."""

    x: int
    y: int
    color: tuple[int, int, int]
    edible: bool = False
    eaten: bool = False


@dataclass
class BackendTestStatus:
    """Sample flags for the current screen."""

    screen: str = "playing"
    paused: bool = False
    game_over: bool = False
    won: bool = False
    level_complete: bool = False


@dataclass
class BackendTestState:
    """Example of the data the display may receive from the backend."""

    maze: list[list[int]]
    player: BackendTestPosition
    ghosts: list[BackendTestGhost]
    pacgums: set[tuple[int, int]]
    super_pacgums: set[tuple[int, int]]
    score: int = 0
    lives: int = 3
    level: int = 1
    remaining_time: float = 90.0
    status: BackendTestStatus = field(default_factory=BackendTestStatus)
    highscores: list[tuple[str, int]] = field(default_factory=list)
    cheat_mode: bool = False
    cheats: set[str] = field(default_factory=set)
    # Keep the generated grid only for temporary wall checks in MockBackend.
    maze_grid: MazeGrid | None = field(default=None, repr=False, compare=False)
    power_time_remaining: float = 0.0


def _nearest_open_cell(
        maze: MazeGrid,
        target: tuple[int, int],
        used: set[tuple[int, int]],
) -> tuple[int, int] | None:
    """Find the nearest open maze cell that is not already used."""
    candidates = [
        (x, y)
        for y in range(maze.height)
        for x in range(maze.width)
        if maze.is_open((x, y)) and (x, y) not in used
    ]
    if not candidates:
        return None
    return min(
        candidates,
        key=lambda position: (
            abs(position[0] - target[0]) + abs(position[1] - target[1]),
            position[1],
            position[0],
        ),
    )


def create_sample_state(
        width: int = 17,
        height: int = 15,
        seed: int = 42,
        *,
        maze: MazeGrid | None = None,
        level: int = 1,
) -> BackendTestState:
    """Create one stable sample state to draw in the display.

    Reuse the supplied maze, or generate one through the existing wrapper.
    Character and food positions are chosen from open cells. Small dots
    start at 42 and increase by 12 per level, capped by available cells.
    The seed makes their scattered placement repeatable.
    """
    if isinstance(level, bool) or not isinstance(level, int) or level < 1:
        raise ValueError("Sample level must be a positive integer.")
    if maze is None:
        maze = generate_maze(width=width, height=height, seed=seed)
    center = (maze.width // 2, maze.height // 2)
    player_cell = center
    if not maze.is_open(player_cell):
        player_cell = _nearest_open_cell(maze, center, set()) or maze.entry

    used_cells = {player_cell}
    corners = (
        (0, 0),
        (maze.width - 1, 0),
        (0, maze.height - 1),
        (maze.width - 1, maze.height - 1),
    )

    super_pacgums: set[tuple[int, int]] = set()
    for corner in corners:
        cell = _nearest_open_cell(maze, corner, used_cells)
        if cell is not None:
            used_cells.add(cell)
            super_pacgums.add(cell)

    ghost_colors = (
        (255, 0, 0),
        (255, 105, 180),
        (0, 255, 255),
        (255, 165, 0),
    )
    ghosts: list[BackendTestGhost] = []
    for corner, color in zip(corners, ghost_colors):
        cell = _nearest_open_cell(maze, corner, used_cells)
        if cell is not None:
            used_cells.add(cell)
            ghosts.append(BackendTestGhost(cell[0], cell[1], color))

    open_cells = {
        (x, y)
        for y in range(maze.height)
        for x in range(maze.width)
        if maze.is_open((x, y))
    }
    candidates = sorted(open_cells - used_cells)
    dot_count = min(42 + 12 * (level - 1), len(candidates))
    pacgums = set(Random(seed).sample(candidates, dot_count))

    return BackendTestState(
        maze=maze.cells,
        player=BackendTestPosition(player_cell[0], player_cell[1]),
        ghosts=ghosts,
        pacgums=pacgums,
        super_pacgums=super_pacgums,
        maze_grid=maze,
        level=level,
    )
