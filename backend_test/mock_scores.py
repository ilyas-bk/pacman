"""Temporary score backend for display tests, not the team's final backend.

Replace MockScores when the real backend is ready. Name checks, sorting,
and file storage stay here, never in the display.
"""

import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from src.display.status_display import EndState


MAX_NAME_LENGTH = 10
MAX_SCORES = 10


def valid_name(name: str) -> bool:
    """Allow 1-10 ASCII letters, numbers, or spaces."""
    if name.strip() == "" or len(name) > MAX_NAME_LENGTH:
        return False
    for character in name:
        if not character.isascii():
            return False
        if not character.isalnum() and character != " ":
            return False
    return True


def score_value(row: tuple[str, int]) -> int:
    """Tell sort() to compare points, not names."""
    return row[1]


def load_scores(path: Path) -> list[tuple[str, int]]:
    """Read demo records. Never replace a broken file with an empty list."""
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        return []
    if not isinstance(data, list):
        raise ValueError("The score file must contain a list.")
    scores = []
    for entry in data:
        if not isinstance(entry, dict):
            raise ValueError("Each score must contain a name and points.")
        name = entry.get("name")
        points = entry.get("score")
        if not isinstance(name, str) or not valid_name(name):
            raise ValueError("A saved player name is invalid.")
        if isinstance(points, bool) or not isinstance(points, int):
            raise ValueError("A saved score must be a whole number.")
        if points < 0:
            raise ValueError("A saved score cannot be negative.")
        scores.append((name, points))
    scores.sort(key=score_value, reverse=True)
    return scores[:MAX_SCORES]


def save_score(path: Path, name: str, points: int) -> None:
    """Save a demo result safely, keeping the best ten."""
    name = name.strip()
    if not valid_name(name):
        raise ValueError("Use 1-10 letters, numbers, or spaces.")
    if isinstance(points, bool) or not isinstance(points, int) or points < 0:
        raise ValueError("The score must be a non-negative whole number.")
    scores = load_scores(path)
    scores.append((name, points))
    scores.sort(key=score_value, reverse=True)
    data = []
    for row in scores[:MAX_SCORES]:
        data.append({"name": row[0], "score": row[1]})

    # Write fully before replacing the old records.
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                prefix=".pacman-scores-",
                                delete=False) as file:
            temporary_path = Path(file.name)
            json.dump(data, file, indent=2)
            file.write("\n")
        temporary_path.replace(path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


class MockScores:
    """Small temporary connection the display can later replace."""

    max_name_length = MAX_NAME_LENGTH

    def __init__(self, config: dict,
                 config_path: Path = Path("config.json")) -> None:
        self.path = Path(config.get("highscore_filename", "highscores.json"))
        if not self.path.is_absolute():
            self.path = config_path.resolve().parent / self.path

    def get_highscores(self) -> list[tuple[str, int]]:
        """Give the display ready-to-show rows, already sorted."""
        return load_scores(self.path)

    def submit_name(self, name: str, state: EndState) -> None:
        """Use the backend's final score, not points chosen by the display."""
        if not state.status.game_over and not state.status.won:
            raise ValueError("The game has not ended yet.")
        if name.strip() == "":
            raise ValueError("Please enter your name first.")
        save_score(self.path, name, state.score)
