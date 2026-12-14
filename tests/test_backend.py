"""Tests for the real backend and its score storage."""

import json
import unittest
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from src.backend import Backend, GameConnection, GhostMode
from src.backend.models import Ghost
from src.backend.pathing import distance_map
from src.backend.scores import HighScores
from src.display.maze import DIRECTIONS, MazeGrid


CONFIG = {
    "level": [{"width": 15, "height": 15}],
    "lives": 3,
    "seed": 123,
    "level_max_time": 120,
    "points_per_pacgum": 10,
    "points_per_super_pacgum": 50,
    "points_per_ghost": 200,
    "highscore_filename": "highscores.json",
}


def make_backend(seed: int = 0) -> Backend:
    """Create a repeatable game for one test."""
    return Backend(CONFIG, rng=Random(seed))


def approach_cell(backend: Backend, cell: tuple[int, int]) -> tuple:
    """Return a legal neighbouring cell and the direction into cell."""
    for direction, (change_x, change_y, _, _) in DIRECTIONS.items():
        neighbour = (cell[0] - change_x, cell[1] - change_y)
        if backend.maze.can_move(neighbour, direction):
            return neighbour, direction
    raise AssertionError("The cell has no open neighbour.")


class PlayerTests(unittest.TestCase):
    """Check buffered movement and food points."""

    def test_player_waits_for_input(self) -> None:
        backend = make_backend()
        start = backend.state.player.position
        backend.update(1.0)
        self.assertEqual(backend.state.player.position, start)

    def test_player_moves_and_collects_pacgum(self) -> None:
        backend = make_backend()
        state = backend.state
        direction = state.player.direction
        change_x, change_y, _, _ = DIRECTIONS[direction]
        next_cell = (
            state.player.x + change_x,
            state.player.y + change_y,
        )
        state.pacgums.add(next_cell)
        score = state.score
        backend.request_direction(direction)
        backend.update(0.2)
        self.assertEqual(state.player.position, next_cell)
        self.assertEqual(state.score, score + 10)

    def test_pause_stops_the_world(self) -> None:
        backend = make_backend()
        backend.request_direction("up")
        backend.update(0.2)
        position = backend.state.player.position
        backend.toggle_pause()
        backend.update(1.0)
        self.assertEqual(backend.state.player.position, position)
        backend.toggle_pause()
        backend.update(0.2)
        self.assertNotEqual(backend.state.player.position, position)


class GhostTests(unittest.TestCase):
    """Check the two ghost behaviours and frightened ghosts."""

    def test_ghosts_alternate_between_modes(self) -> None:
        backend = make_backend()
        backend.state.ghosts.clear()
        for _ in range(15):
            backend.update(0.5)
        self.assertIs(backend.ghost_mode, GhostMode.FOLLOWING)
        for _ in range(41):
            backend.update(0.5)
        self.assertIs(backend.ghost_mode, GhostMode.SCATTERED)

    def test_following_ghost_moves_closer(self) -> None:
        maze = MazeGrid(cells=[[0, 0, 0, 0, 0]], entry=(0, 0), exit=(4, 0))
        ghost = Ghost(
            0, 0, (255, 0, 0),
            mode=GhostMode.FOLLOWING,
            direction="left",
        )
        distances = distance_map(maze, (4, 0))
        direction = ghost.choose_direction(maze, distances, Random(0))
        self.assertEqual(direction, "right")
        self.assertLess(distances[(1, 0)], distances[(0, 0)])

    def test_super_pacgum_makes_ghosts_edible(self) -> None:
        backend = make_backend()
        state = backend.state
        cell = next(iter(state.super_pacgums))
        neighbour, direction = approach_cell(backend, cell)
        state.player.x, state.player.y = neighbour
        score = state.score
        backend.request_direction(direction)
        backend.update(0.2)
        self.assertEqual(state.score, score + 50)
        self.assertGreater(state.power_time_remaining, 0)
        self.assertTrue(all(
            ghost.edible for ghost in state.ghosts if not ghost.eaten
        ))

    def test_edible_ghost_is_eaten(self) -> None:
        backend = make_backend()
        state = backend.state
        ghost = state.ghosts[0]
        state.power_time_remaining = 1.0
        ghost.edible = True
        state.player.x, state.player.y = ghost.position
        score = state.score
        backend._resolve_ghost_contact()
        self.assertTrue(ghost.eaten)
        self.assertFalse(ghost.edible)
        self.assertEqual(state.score, score + 200)

    def test_power_expiry_revives_eaten_ghost(self) -> None:
        backend = make_backend()
        state = backend.state
        ghost = state.ghosts[0]
        ghost.eaten = True
        state.power_time_remaining = 0.01
        backend.update(0.02)
        self.assertFalse(ghost.eaten)
        self.assertEqual(ghost.position, ghost.spawn)

    def test_blocked_cell_is_not_chosen(self) -> None:
        maze = MazeGrid(cells=[[0, 0, 0, 0, 0]], entry=(0, 0), exit=(4, 0))
        ghost = Ghost(2, 0, (255, 0, 0), direction="right")
        distances = distance_map(maze, (0, 0))
        direction = ghost.choose_direction(
            maze, distances, Random(0), blocked=[(3, 0)],
        )
        self.assertEqual(direction, "left")
        self.assertIsNone(ghost.choose_direction(
            maze, distances, Random(0), blocked=[(1, 0), (3, 0)],
        ))

    def test_visible_ghosts_never_share_a_cell(self) -> None:
        backend = make_backend(seed=9)
        for _ in range(3000):
            backend.update(0.01)
            positions = [
                ghost.position
                for ghost in backend.state.ghosts
                if not ghost.eaten
            ]
            self.assertEqual(len(positions), len(set(positions)))

    def test_revived_ghost_avoids_occupied_spawn(self) -> None:
        backend = make_backend()
        state = backend.state
        ghost = state.ghosts[0]
        other = state.ghosts[1]
        ghost.spawn = other.position
        ghost.eaten = True
        state.power_time_remaining = 0.01
        backend.update(0.02)
        self.assertNotEqual(ghost.position, other.position)
        positions = [item.position for item in state.ghosts]
        self.assertEqual(len(positions), len(set(positions)))


class LevelTests(unittest.TestCase):
    """Check lives, timeouts, and level progress."""

    def test_timeout_costs_one_life_and_resets_clock(self) -> None:
        backend = make_backend()
        state = backend.state
        state.remaining_time = 0.01
        backend.update(0.02)
        self.assertEqual(state.lives, 2)
        self.assertEqual(state.remaining_time, CONFIG["level_max_time"])
        self.assertFalse(state.status.game_over)

    def test_cheat_completion_wins_a_single_level_game(self) -> None:
        backend = make_backend()
        backend.request_cheat("toggle_mode")
        backend.state.score = 1234
        backend.request_cheat("complete_level")
        self.assertTrue(backend.state.status.won)
        self.assertEqual(backend.state.score, 1234)


class ScoreTests(unittest.TestCase):
    """Check sorting, name checks, and saved rows."""

    def test_scores_are_sorted_and_limited(self) -> None:
        with TemporaryDirectory() as directory:
            scores = HighScores(Path(directory) / "scores.json")
            scores.add("Zoe", 50)
            scores.add("Adam", 100)
            scores.add("Amy", 75)
            self.assertEqual(scores.load(), [
                ("Adam", 100), ("Amy", 75), ("Zoe", 50),
            ])
            self.assertEqual(scores.best(), 100)

    def test_bad_names_and_points_are_rejected(self) -> None:
        with TemporaryDirectory() as directory:
            scores = HighScores(Path(directory) / "scores.json")
            for name in ("", "toolongname!", "é"):
                with self.assertRaises(ValueError):
                    scores.add(name, 10)
            with self.assertRaises(ValueError):
                scores.add("Amy", -1)

    def test_connection_rejects_unfinished_game(self) -> None:
        backend = make_backend()
        connection = GameConnection(CONFIG, Path("config.json"))
        with self.assertRaises(ValueError):
            connection.submit_name("Amy", backend.state)

    def test_connection_saves_finished_game(self) -> None:
        backend = make_backend()
        backend.state.status.won = True
        backend.state.score = 42

        with TemporaryDirectory() as directory:
            connection = GameConnection(CONFIG, Path("config.json"))
            connection.scores = HighScores(Path(directory) / "scores.json")
            connection.submit_name("Amy", backend.state)
            self.assertEqual(connection.get_highscores(), [("Amy", 42)])

            with open(connection.scores.path, encoding="utf-8") as file:
                saved = json.load(file)
            self.assertEqual(saved, [{"name": "Amy", "score": 42}])


if __name__ == "__main__":
    unittest.main()
