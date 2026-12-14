"""Read, sort, and save the ten best Pac-Man scores."""

import json
from pathlib import Path
from tempfile import NamedTemporaryFile


MAX_NAME_LENGTH = 10
MAX_SCORES = 10
DEFAULT_FILENAME = "highscores.json"

Score = tuple[str, int]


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


def _score_value(row: Score) -> int:
    """Tell sort() to compare points, not names."""
    return row[1]


class HighScores:
    """Load, sort, and safely store the best results in a JSON file."""

    max_name_length = MAX_NAME_LENGTH
    max_scores = MAX_SCORES

    def __init__(self, path: Path) -> None:
        self.path = Path(path)

    @classmethod
    def from_config(
            cls,
            config: dict,
            config_path: Path,
    ) -> "HighScores":
        """Build the score file path from a checked configuration."""
        path = Path(config.get("highscore_filename", DEFAULT_FILENAME))
        if not path.is_absolute():
            path = config_path.resolve().parent / path
        return cls(path)

    def load(self) -> list[Score]:
        """Return saved rows, highest score first."""
        try:
            with open(self.path, "r", encoding="utf-8") as file:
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
        scores.sort(key=_score_value, reverse=True)
        return scores[:MAX_SCORES]

    def add(self, name: str, points: int) -> None:
        """Check one result and save the new best ten."""
        name = name.strip()
        if not valid_name(name):
            raise ValueError("Use 1-10 letters, numbers, or spaces.")
        if isinstance(points, bool) or not isinstance(points, int):
            raise ValueError("The score must be a whole number.")
        if points < 0:
            raise ValueError("The score cannot be negative.")

        scores = self.load()
        scores.append((name, points))
        scores.sort(key=_score_value, reverse=True)
        rows = [
            {"name": row[0], "score": row[1]}
            for row in scores[:MAX_SCORES]
        ]
        self._write(rows)

    def best(self) -> int:
        """Return the highest saved score, or zero when there are none."""
        scores = self.load()
        return scores[0][1] if scores else 0

    def _write(self, rows: list[dict[str, object]]) -> None:
        """Write fully before replacing the old score file."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = None
        try:
            with NamedTemporaryFile(
                    mode="w",
                    encoding="utf-8",
                    dir=self.path.parent,
                    prefix=".pacman-scores-",
                    delete=False,
            ) as file:
                temporary_path = Path(file.name)
                json.dump(rows, file, indent=2)
                file.write("\n")
            temporary_path.replace(self.path)
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)
