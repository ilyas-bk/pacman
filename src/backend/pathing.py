"""Shortest-path distances through the maze."""

from collections import deque

from src.display.maze import MazeGrid

from .models import Position


def distance_map(maze: MazeGrid, start: Position) -> dict[Position, int]:
    """Return the number of steps from start to every reachable cell."""
    distances = {start: 0}
    queue: deque[Position] = deque([start])
    while queue:
        position = queue.popleft()
        next_distance = distances[position] + 1
        for _, destination in maze.available_moves(position):
            if destination not in distances:
                distances[destination] = next_distance
                queue.append(destination)
    return distances
