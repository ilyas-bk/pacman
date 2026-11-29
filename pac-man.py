"""Start the Pac-Man display with one configuration file."""

import json
import sys
from pathlib import Path

import pygame

from src.common.backend_api import BackendConnection
from src.display.config import load_config
from src.display.main_despaly import des_main
from src.display.maze import MazeGenerationError


def connect_backend(config: dict, config_path: Path) -> BackendConnection:
    """Replace this function body with the real backend constructor."""
    raise ValueError(
        "The real backend is not connected yet. "
        "Use 'make demo' to play with temporary data."
    )


def main() -> int:
    """Read one config path, then start the game display."""
    if len(sys.argv) != 2:
        print("Usage: python3 pac-man.py CONFIG_FILE", file=sys.stderr)
        return 2

    config_path = Path(sys.argv[1])

    try:
        config = load_config(config_path)
        connection = connect_backend(config, config_path)
        des_main(config, connection)
    except json.JSONDecodeError as error:
        print(
            "Error: invalid JSON at line " + str(error.lineno)
            + ", column " + str(error.colno) + ".",
            file=sys.stderr,
        )
        return 2
    except (OSError, UnicodeError, ValueError, MazeGenerationError,
            pygame.error) as error:
        print("Error: " + str(error), file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
