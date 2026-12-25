"""Read and check the configuration file.

Lines starting with ``#`` are comments. A missing or invalid value is
replaced by its default, with a warning. Unknown keys are ignored.
"""

import json
import logging
import sys
from pathlib import Path
from typing import Any


Config = dict[str, Any]


LEVEL_COUNT = 10
DEFAULT_LEVEL = {"width": 15, "height": 15}
DEFAULT_SCORE_FILE = "highscores.json"


def read_int(data: Config, key: str, default: int, minimum: int,
             maximum: int, label: str = "") -> int:
    """Return data[key] if it is a whole number in range, else default."""
    label = label or key
    value = data.get(key)
    if type(value) is int and minimum <= value <= maximum:
        return value
    if key not in data:
        logging.warning("%s is missing. Using %s.", label, default)
    else:
        logging.warning("%s must be an integer from %s to %s. Using %s.",
                        label, minimum, maximum, default)
    return default


def read_score_file(data: Config) -> str:
    value = data.get("highscore_filename")
    if (isinstance(value, str) and value.strip()
            and "\x00" not in value and "#" not in value):
        return value
    logging.warning("highscore_filename is missing or invalid. Using %s.",
                    DEFAULT_SCORE_FILE)
    return DEFAULT_SCORE_FILE


def read_levels(data: Config) -> list[dict[str, int]]:
    """Read the level sizes, then fill up to ten levels with 15x15."""
    raw_levels = data.get("level")
    if not isinstance(raw_levels, list):
        logging.warning("level is missing or not a list. Using defaults.")
        raw_levels = []

    levels = []
    for number, raw in enumerate(raw_levels, start=1):
        label = f"level[{number}]"
        if not isinstance(raw, dict):
            logging.warning("%s must be an object. Skipping it.", label)
            continue
        levels.append({
            "width": read_int(raw, "width", 15, 15, 25, label + ".width"),
            "height": read_int(raw, "height", 15, 15, 25, label + ".height"),
        })

    if len(levels) < LEVEL_COUNT:
        logging.warning("Fewer than %s valid levels. Adding %s default ones.",
                        LEVEL_COUNT, LEVEL_COUNT - len(levels))
        levels += [dict(DEFAULT_LEVEL)
                   for _ in range(LEVEL_COUNT - len(levels))]
    return levels


def validate_config(raw: object) -> Config:
    """Return a complete config with only known, checked keys."""
    if not isinstance(raw, dict):
        logging.warning("The config must be an object. Using defaults.")
        raw = {}
    return {
        "lives": read_int(raw, "lives", 3, 3, 3),
        "seed": read_int(raw, "seed", 42, 1, sys.maxsize),
        "level_max_time": read_int(raw, "level_max_time", 90, 1, 600),
        "points_per_pacgum": read_int(raw, "points_per_pacgum",
                                      10, 1, 10000),
        "points_per_super_pacgum": read_int(raw, "points_per_super_pacgum",
                                            50, 1, 10000),
        "points_per_ghost": read_int(raw, "points_per_ghost", 200, 1, 10000),
        "highscore_filename": read_score_file(raw),
        "level": read_levels(raw),
    }


def reject_constant(value: str) -> None:
    """Reject NaN and Infinity, which are not standard JSON."""
    raise ValueError("Invalid JSON constant: " + value)


def load_config(path: Path) -> Config:
    """Read the file, drop comment lines, and check every setting.

    A relative score file is placed next to the config file.
    """
    text = path.read_text(encoding="utf-8")
    # Blank the comment lines instead of deleting them, so JSON error
    # messages keep the real line numbers.
    lines = ["" if line.lstrip().startswith("#") else line
             for line in text.split("\n")]
    config = validate_config(
        json.loads("\n".join(lines), parse_constant=reject_constant),
    )
    score_file = Path(config["highscore_filename"])
    if not score_file.is_absolute():
        score_file = path.resolve().parent / score_file
    config["highscore_filename"] = str(score_file)
    return config
