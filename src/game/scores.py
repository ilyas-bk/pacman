"""Load and save the ten best scores in a JSON file."""

import json
from pathlib import Path
from typing import TypeGuard


MAX_NAME_LENGTH = 10
MAX_SCORES = 10


def valid_name(name: str) -> bool:
    """Allow 1-10 ASCII letters, digits, or spaces."""
    return (0 < len(name.strip()) and len(name) <= MAX_NAME_LENGTH
            and all(c.isascii() and (c.isalnum() or c == " ") for c in name))


def valid_points(points: object) -> TypeGuard[int]:
    return type(points) is int and points >= 0


class HighScores:
    """The best results, highest first, stored in one JSON file."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def load(self) -> list[tuple[str, int]]:
        """Return saved (name, score) rows, highest score first."""
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return []
        if not isinstance(data, list):
            raise ValueError("The score file must contain a list.")
        rows = []
        for entry in data:
            name = entry.get("name") if isinstance(entry, dict) else None
            points = entry.get("score") if isinstance(entry, dict) else None
            if not isinstance(name, str) or not valid_name(name):
                raise ValueError("A saved player name is invalid.")
            if not valid_points(points):
                raise ValueError("A saved score is invalid.")
            rows.append((name, points))
        rows.sort(key=lambda row: row[1], reverse=True)
        return rows[:MAX_SCORES]

    def add(self, name: str, points: int) -> None:
        """Check one result, then save the new best ten."""
        name = name.strip()
        if not valid_name(name):
            raise ValueError("Use 1-10 letters, numbers, or spaces.")
        if not valid_points(points):
            raise ValueError("The score must be a whole number, 0 or more.")
        rows = self.load() + [(name, points)]
        rows.sort(key=lambda row: row[1], reverse=True)
        data = [{"name": n, "score": s} for n, s in rows[:MAX_SCORES]]

        # Write a temporary file first so a crash cannot corrupt the scores.
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_name(self.path.name + ".tmp")
        temporary.write_text(json.dumps(data, indent=2) + "\n",
                             encoding="utf-8")
        temporary.replace(self.path)
