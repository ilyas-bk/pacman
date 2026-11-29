"""Run the display with temporary data until the real backend is ready.

From the project root: python3 -m backend_test.run_demo config.json
"""

import json
import sys
from pathlib import Path

import pygame

from .connection import DemoConnection
from src.display.config import load_config
from src.display.main_despaly import des_main
from src.display.maze import MazeGenerationError


def main() -> int:
    """Read one config path, then start the game display."""
    if len(sys.argv) != 2:
        print("Usage: python3 -m backend_test.run_demo CONFIG_FILE",
              file=sys.stderr)
        return 2

    config_path = Path(sys.argv[1])

    try:
        config = load_config(config_path)
        connection = DemoConnection(config, config_path)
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
