"""Start Pac-Man: python3 pac-man.py CONFIG_FILE"""

import json
import sys
from pathlib import Path

import pygame

from src.config import load_config
from src.game.maze import MazeGenerationError
from src.ui.app import run


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python3 pac-man.py CONFIG_FILE", file=sys.stderr)
        return 2
    try:
        run(load_config(Path(sys.argv[1])))
    except json.JSONDecodeError as error:
        print(f"Error: invalid JSON at line {error.lineno}, "
              f"column {error.colno}.", file=sys.stderr)
        return 2
    except (OSError, UnicodeError, ValueError, MazeGenerationError,
            pygame.error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
