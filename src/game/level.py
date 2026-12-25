"""Place the player, ghosts, and food in a new maze."""

from collections import deque
from collections.abc import Iterable

from .characters import Ghost, Player
from .maze import DIRECTIONS, MazeGrid, Position


GHOST_COLORS = ("red", "pink", "blue", "yellow")


def distance_map(maze: MazeGrid, start: Position) -> dict[Position, int]:
    """Return the number of steps from start to every reachable cell."""
    distances = {start: 0}
    queue = deque([start])
    while queue:
        position = queue.popleft()
        for _, cell in maze.available_moves(position):
            if cell not in distances:
                distances[cell] = distances[position] + 1
                queue.append(cell)
    return distances


def nearest(cells: Iterable[Position], target: Position) -> Position | None:
    """Return the cell closest to target, or None when there are none."""
    return min(
        cells,
        key=lambda cell: (
            abs(cell[0] - target[0]) + abs(cell[1] - target[1]),
            cell[1],
            cell[0],
        ),
        default=None,
    )


def first_open_direction(maze: MazeGrid, position: Position) -> str:
    for direction in DIRECTIONS:
        if maze.can_move(position, direction):
            return direction
    return "right"


def create_level(
        maze: MazeGrid,
) -> tuple[Player, list[Ghost], set[Position], set[Position]]:
    """Return the player, ghosts, pacgums, and super-pacgums for a maze.

    The player starts near the centre. Super-pacgums and ghosts start near
    the four corners. Every other reachable cell gets a pacgum.
    """
    centre = (maze.width // 2, maze.height // 2)
    player_cell = nearest(maze.open_cells(), centre)
    if player_cell is None:
        raise ValueError("The generated maze has no open cells.")

    reachable = set(distance_map(maze, player_cell))
    used = {player_cell}
    corners = [(0, 0), (maze.width - 1, 0),
               (0, maze.height - 1), (maze.width - 1, maze.height - 1)]

    def pick_near_corners() -> list[Position]:
        picked = []
        for corner in corners:
            cell = nearest(reachable - used, corner)
            if cell is not None:
                used.add(cell)
                picked.append(cell)
        return picked

    super_pacgums = set(pick_near_corners())
    ghosts = [
        Ghost(x, y, first_open_direction(maze, (x, y)), color=color)
        for (x, y), color in zip(pick_near_corners(), GHOST_COLORS)
    ]
    player = Player(*player_cell, first_open_direction(maze, player_cell))
    pacgums = reachable - used
    return player, ghosts, pacgums, super_pacgums
