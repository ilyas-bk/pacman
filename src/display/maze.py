"""Read mazes from the assigned generator and check their walls."""

from dataclasses import dataclass

Position = tuple[int, int]  # (column, row)

# Each direction gives change_x, change_y, wall, opposite_wall.
DIRECTIONS = {
    "up": (0, -1, 1, 4),
    "right": (1, 0, 2, 8),
    "down": (0, 1, 4, 1),
    "left": (-1, 0, 8, 2),
}


class MazeGenerationError(RuntimeError):
    """The assigned package could not create a maze."""


@dataclass
class MazeGrid:
    """Store the maze rows and the entry and exit positions."""

    cells: list[list[int]]
    entry: Position
    exit: Position

    def __post_init__(self) -> None:
        """Check the rows, wall values and endpoints."""
        if not self.cells or not self.cells[0]:
            raise ValueError("The maze must contain at least one cell.")

        width = len(self.cells[0])
        for row in self.cells:
            if len(row) != width:
                raise ValueError("Every maze row must have the same width.")
            for cell in row:
                if isinstance(cell, bool) or not isinstance(cell, int):
                    raise ValueError("Every maze cell must be an integer.")
                if cell < 0 or cell > 15:
                    raise ValueError("Every maze cell must be from 0 to 15.")

        if not self.inside(self.entry) or not self.inside(self.exit):
            position_error = "The maze entry and exit must be inside the maze."
            raise ValueError(position_error)

    @property
    def width(self) -> int:
        """Return the number of columns."""
        return len(self.cells[0])

    @property
    def height(self) -> int:
        """Return the number of rows."""
        return len(self.cells)

    def inside(self, position: Position) -> bool:
        """Check whether the position is inside the maze."""
        x, y = position
        if x < 0 or x >= self.width:
            return False
        if y < 0 or y >= self.height:
            return False
        return True

    def cell(self, position: Position) -> int | None:
        """Return the wall value or None outside the maze."""
        if not self.inside(position):
            return None
        x, y = position
        return self.cells[y][x]

    def is_open(self, position: Position) -> bool:
        """Check for a usable cell. Value 15 means four closed walls."""
        value = self.cell(position)
        if value is None or value == 15:
            return False
        return True

    def can_move(self, position: Position, direction: str) -> bool:
        """Check both sides of the passage between two cells."""
        if direction not in DIRECTIONS:
            return False
        if not self.is_open(position):
            return False

        values = DIRECTIONS[direction]
        change_x, change_y, wall, opposite_wall = values
        next_x = position[0] + change_x
        next_y = position[1] + change_y
        next_position = (next_x, next_y)
        if not self.is_open(next_position):
            return False

        current_cell = self.cell(position)
        next_cell = self.cell(next_position)
        if current_cell is None or next_cell is None:
            return False
        if (current_cell & wall) != 0:
            return False
        if (next_cell & opposite_wall) != 0:
            return False
        return True

    def available_moves(
        self, position: Position,
    ) -> list[tuple[str, Position]]:
        """List each allowed direction and its destination."""
        moves = []
        for direction, values in DIRECTIONS.items():
            if self.can_move(position, direction):
                change_x = values[0]
                change_y = values[1]
                next_x = position[0] + change_x
                next_y = position[1] + change_y
                destination = (next_x, next_y)
                moves.append((direction, destination))
        return moves


def generate_maze(width: int, height: int, seed: int = 0) -> MazeGrid:
    """Generate a maze. Use seed 0 for a random maze."""
    if isinstance(width, bool) or not isinstance(width, int):
        raise ValueError("Maze width must be an integer.")
    if isinstance(height, bool) or not isinstance(height, int):
        raise ValueError("Maze height must be an integer.")

    size_error = "Maze width and height must be from 15 to 25."
    if width < 15 or width > 25:
        raise ValueError(size_error)
    if height < 15 or height > 25:
        raise ValueError(size_error)

    seed_error = "Maze seed must be a non-negative integer."
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError(seed_error)
    if seed < 0:
        raise ValueError(seed_error)

    try:
        from mazegenerator import MazeGenerator

        generator = MazeGenerator(
            size=(width, height), perfect=False, seed=seed,
        )
        cells = []
        for row in generator.maze:
            cells.append(list(row))
        return MazeGrid(cells, generator.maze_entry, generator.maze_exit)
    except Exception as error:
        message = f"Could not generate the maze: {error}"
        raise MazeGenerationError(message) from error
