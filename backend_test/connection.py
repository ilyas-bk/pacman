"""Connect the separate playable demo to the final display interface.

Only run_demo.py uses this connection; the final launcher does not.
No display file needs to import this folder.
"""

from pathlib import Path

from src.display.maze import generate_maze
from src.display.status_display import EndState

from .mock_backend import MockBackend
from .mock_data import create_sample_state
from .mock_scores import MockScores


class DemoConnection:
    """Keep sample game setup and score storage out of the display."""

    def __init__(self, config: dict, config_path: Path) -> None:
        self.scores = MockScores(config, config_path)

    def get_highscores(self) -> list[tuple[str, int]]:
        """Read ready-to-draw rows from the demo score helper."""
        return self.scores.get_highscores()

    def submit_name(self, name: str, state: EndState) -> None:
        """Let the demo helper check the name and save the result."""
        self.scores.submit_name(name, state)

    def start_game(self, config: dict) -> MockBackend:
        """Create new sample levels each time Start Game is selected."""
        states = []
        level_number = 1
        for level in config["level"]:
            maze = generate_maze(
                width=level["width"], height=level["height"],
                seed=config["seed"],
            )
            state = create_sample_state(
                maze=maze, seed=config["seed"], level=level_number,
            )
            state.lives = config["lives"]
            state.remaining_time = float(config["level_max_time"])
            states.append(state)
            level_number = level_number + 1

        return MockBackend(
            states,
            points_per_pacgum=config.get("points_per_pacgum", 10),
            points_per_super_pacgum=config.get("points_per_super_pacgum", 50),
            points_per_ghost=config.get("points_per_ghost", 200),
        )
