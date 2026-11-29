"""Shared connection between the game backend and the display."""

from typing import Protocol

from src.display.game_display import GameObjectState
from src.display.hud_display import HudState
from src.display.maze import MazeGrid
from src.display.status_display import EndState, ScoreBackend


class DisplayState(GameObjectState, HudState, EndState, Protocol):
    """Read game values. The display must not change them."""


class GameBackend(Protocol):
    """The backend owns movement, levels, pause, and cheat effects."""

    @property
    def state(self) -> DisplayState:
        """Return the current game values, including cheat_mode."""
        ...

    @property
    def maze(self) -> MazeGrid:
        """Return the current level's maze."""
        ...

    def update(self, elapsed_seconds: float) -> None:
        """Advance the game by the time since the last frame."""
        ...

    def request_direction(self, direction: str) -> None:
        """Receive up, down, left, or right from the player."""
        ...

    def toggle_pause(self) -> None:
        """Pause or resume the current game."""
        ...

    def request_cheat(self, action: str) -> None:
        """Receive toggle_mode or complete_level; check rules here."""
        ...


class BackendConnection(ScoreBackend, Protocol):
    """Start fresh games and keep score storage outside the display."""

    def start_game(self, config: dict) -> GameBackend:
        """Create a fresh game with the checked configuration."""
        ...
