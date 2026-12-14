"""Connect the real backend and score storage to the display."""

from pathlib import Path

from src.display.status_display import EndState

from .backend import Backend
from .scores import HighScores


class GameConnection:
    """Start fresh games and keep the score file outside the display."""

    def __init__(self, config: dict, config_path: Path) -> None:
        self.scores = HighScores.from_config(config, config_path)

    def get_highscores(self) -> list[tuple[str, int]]:
        """Return saved rows, highest score first."""
        return self.scores.load()

    def submit_name(self, name: str, state: EndState) -> None:
        """Save the finished game's score under a checked name."""
        if not state.status.game_over and not state.status.won:
            raise ValueError("The game has not ended yet.")
        if name.strip() == "":
            raise ValueError("Please enter your name first.")
        self.scores.add(name, state.score)

    def start_game(self, config: dict) -> Backend:
        """Create a new game from the checked configuration."""
        return Backend(config)
