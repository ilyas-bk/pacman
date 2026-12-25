"""The maze grid, built with the assigned ``mazegenerator`` package.

A position is ``(x, y)``: x is the column and y is the row.
Each cell is a number whose bits are walls: 1 north, 2 east, 4 south, 8 west.
"""

from dataclasses import dataclass


Position = tuple[int, int]

# direction: (change_x, change_y, wall on this cell, wall on the next cell)
DIRECTIONS = {
    "up": (0, -1, 1, 4),
    "right": (1, 0, 2, 8),
    "down": (0, 1, 4, 1),
    "left": (-1, 0, 8, 2),
}
OPPOSITE = {"up": "down", "down": "up", "left": "right", "right": "left"}
CLOSED_CELL = 15  # Walls on all four sides (used by the package's "42").


class MazeGenerationError(RuntimeError):
    """The maze package could not create a maze."""


@dataclass
class MazeGrid:
    """A rectangular grid of wall numbers. Read a cell with cells[y][x]."""

    cells: list[list[int]]

    def __post_init__(self) -> None:
        if not self.cells or not self.cells[0]:
            raise ValueError("The maze must contain at least one cell.")
        for row in self.cells:
            if len(row) != len(self.cells[0]):
                raise ValueError("Every maze row must have the same width.")
            if any(not 0 <= cell <= 15 for cell in row):
                raise ValueError("Every maze cell must be from 0 to 15.")

    @property
    def width(self) -> int:
        return len(self.cells[0])

    @property
    def height(self) -> int:
        return len(self.cells)

    def is_open(self, position: Position) -> bool:
        """Return whether a character can stand on this cell."""
        x, y = position
        inside = 0 <= x < self.width and 0 <= y < self.height
        return inside and self.cells[y][x] != CLOSED_CELL

    def open_cells(self) -> list[Position]:
        """Return every cell a character can stand on."""
        return [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if self.is_open((x, y))
        ]

    def can_move(self, position: Position, direction: str) -> bool:
        """Return whether one step from position in direction is legal."""
        if direction not in DIRECTIONS:
            return False
        change_x, change_y, wall, next_wall = DIRECTIONS[direction]
        x, y = position
        next_x, next_y = x + change_x, y + change_y
        if not self.is_open(position) or not self.is_open((next_x, next_y)):
            return False
        return not (self.cells[y][x] & wall
                    or self.cells[next_y][next_x] & next_wall)

    def available_moves(
            self, position: Position,
    ) -> list[tuple[str, Position]]:
        """Return each legal direction with the cell it leads to."""
        x, y = position
        return [
            (direction, (x + change[0], y + change[1]))
            for direction, change in DIRECTIONS.items()
            if self.can_move(position, direction)
        ]


def generate_maze(width: int, height: int, seed: int) -> MazeGrid:
    """Create a maze with the assigned package (sizes 15 to 25)."""
    if not 15 <= width <= 25 or not 15 <= height <= 25:
        raise ValueError("Maze width and height must be from 15 to 25.")
    try:
        from mazegenerator import MazeGenerator

        generator = MazeGenerator(
            size=(width, height), perfect=False, seed=seed,
        )
        return MazeGrid([list(row) for row in generator.maze])
    except Exception as error:
        raise MazeGenerationError(
            f"Could not generate the maze: {error}",
        ) from error
