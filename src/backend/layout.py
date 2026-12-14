"""Choose spawn cells and food for one generated maze."""

from src.display.maze import MazeGrid

from .models import Ghost, Player, Position, first_open_direction
from .pathing import distance_map


GHOST_COLORS = (
    (255, 0, 0),
    (255, 105, 180),
    (0, 255, 255),
    (255, 165, 0),
)
SUPER_PACGUM_COUNT = len(GHOST_COLORS)


def create_level(
        maze: MazeGrid,
) -> tuple[Player, list[Ghost], set[Position], set[Position]]:
    """Return the player, ghosts, pacgums, and super-pacgums for a maze.

    The player starts near the centre. Ghosts and super-pacgums start near
    the four corners. Every other reachable cell receives one pacgum.
    """
    open_cells = {
        (x, y)
        for y in range(maze.height)
        for x in range(maze.width)
        if maze.is_open((x, y))
    }
    if not open_cells:
        raise ValueError("The generated maze has no open cells.")

    centre = (maze.width // 2, maze.height // 2)
    player_cell = _nearest(open_cells, centre) or centre
    reachable = set(distance_map(maze, player_cell))
    used = {player_cell}
    corners = _corners(maze)

    super_pacgums = set(_pick_cells(
        reachable, corners, used, SUPER_PACGUM_COUNT,
    ))
    ghost_cells = _pick_cells(reachable, corners, used, len(GHOST_COLORS))

    ghosts = []
    for cell, color in zip(ghost_cells, GHOST_COLORS):
        direction = first_open_direction(maze, cell)
        ghosts.append(Ghost(
            cell[0], cell[1], color,
            direction=direction,
            spawn=cell,
            spawn_direction=direction,
        ))

    direction = first_open_direction(maze, player_cell)
    player = Player(
        player_cell[0], player_cell[1],
        direction=direction,
        spawn=player_cell,
        spawn_direction=direction,
    )
    pacgums = reachable - used
    return player, ghosts, pacgums, super_pacgums


def _corners(maze: MazeGrid) -> list[Position]:
    """Return the four corners of a maze."""
    return [
        (0, 0),
        (maze.width - 1, 0),
        (0, maze.height - 1),
        (maze.width - 1, maze.height - 1),
    ]


def _pick_cells(
        cells: set[Position],
        targets: list[Position],
        used: set[Position],
        count: int,
) -> list[Position]:
    """Pick the closest unused cell to each target, most corner-like first."""
    picked = []
    for target in targets[:count]:
        cell = _nearest(cells - used, target)
        if cell is None:
            break
        used.add(cell)
        picked.append(cell)
    return picked


def _nearest(cells: set[Position], target: Position) -> Position | None:
    """Return the closest cell, breaking ties by row and column."""
    if not cells:
        return None
    return min(
        cells,
        key=lambda position: (
            abs(position[0] - target[0]) + abs(position[1] - target[1]),
            position[1],
            position[0],
        ),
    )
