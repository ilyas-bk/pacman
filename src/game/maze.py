from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .game import PacMan


class Maze:
    """class to represent the maze"""
    def __init__(self, game: "PacMan"):
        self.screen = game.screen


