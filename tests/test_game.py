"""Tests for the game rules, scores, and config. No window is opened."""

import json
import unittest
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from src.config import load_config, validate_config
from src.game.characters import Ghost, GhostMode
from src.game.game import Game
from src.game.level import distance_map
from src.game.maze import DIRECTIONS, MazeGrid
from src.game.scores import HighScores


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
CORRIDOR = MazeGrid([[0, 0, 0, 0, 0]])  # Five open cells in a row.


def make_game(seed: int = 0) -> Game:
    """Create a repeatable one-level game."""
    return Game(CONFIG, rng=Random(seed))


def approach_cell(
        game: Game, cell: tuple[int, int],
) -> tuple[tuple[int, int], str]:
    """Return an open neighbour of cell and the direction into cell."""
    for direction, (change_x, change_y, _, _) in DIRECTIONS.items():
        neighbour = (cell[0] - change_x, cell[1] - change_y)
        if game.state.maze.can_move(neighbour, direction):
            return neighbour, direction
    raise AssertionError("The cell has no open neighbour.")


class PlayerTests(unittest.TestCase):

    def test_player_waits_for_input(self) -> None:
        game = make_game()
        start = game.state.player.position
        game.update(0.5)
        self.assertEqual(game.state.player.position, start)

    def test_player_moves_and_collects_pacgum(self) -> None:
        game = make_game()
        state = game.state
        change_x, change_y, _, _ = DIRECTIONS[state.player.direction]
        next_cell = (state.player.x + change_x, state.player.y + change_y)
        state.pacgums.add(next_cell)
        game.request_direction(state.player.direction)
        game.update(0.2)
        self.assertEqual(state.player.position, next_cell)
        self.assertEqual(state.score, 10)

    def test_pause_stops_the_world(self) -> None:
        game = make_game()
        game.request_direction(game.state.player.direction)
        game.update(0.2)
        position = game.state.player.position
        game.toggle_pause()
        game.update(0.5)
        self.assertEqual(game.state.player.position, position)
        game.toggle_pause()
        game.update(0.2)
        self.assertNotEqual(game.state.player.position, position)


class GhostTests(unittest.TestCase):

    def test_ghosts_alternate_between_modes(self) -> None:
        game = make_game()
        game.state.ghosts.clear()
        for _ in range(15):
            game.update(0.5)
        self.assertIs(game.ghost_mode, GhostMode.FOLLOWING)
        for _ in range(41):
            game.update(0.5)
        self.assertIs(game.ghost_mode, GhostMode.SCATTERED)

    def test_following_ghost_moves_closer(self) -> None:
        ghost = Ghost(0, 0, "left", mode=GhostMode.FOLLOWING)
        distances = distance_map(CORRIDOR, (4, 0))
        self.assertEqual(
            ghost.choose_direction(CORRIDOR, distances, Random(0)), "right",
        )

    def test_edible_ghost_runs_away(self) -> None:
        ghost = Ghost(2, 0, "up", edible=True)
        distances = distance_map(CORRIDOR, (4, 0))
        self.assertEqual(
            ghost.choose_direction(CORRIDOR, distances, Random(0)), "left",
        )

    def test_blocked_cell_is_not_chosen(self) -> None:
        ghost = Ghost(2, 0, "right")
        distances = distance_map(CORRIDOR, (0, 0))
        self.assertEqual(ghost.choose_direction(
            CORRIDOR, distances, Random(0), blocked={(3, 0)},
        ), "left")
        self.assertIsNone(ghost.choose_direction(
            CORRIDOR, distances, Random(0), blocked={(1, 0), (3, 0)},
        ))

    def test_super_pacgum_makes_ghosts_edible(self) -> None:
        game = make_game()
        state = game.state
        cell = next(iter(state.super_pacgums))
        neighbour, direction = approach_cell(game, cell)
        state.player.x, state.player.y = neighbour
        game.request_direction(direction)
        game.update(0.2)
        self.assertEqual(state.score, 50)
        self.assertGreater(state.power_time, 0)
        self.assertTrue(all(g.edible for g in state.ghosts if not g.eaten))

    def test_edible_ghost_is_eaten(self) -> None:
        game = make_game()
        state = game.state
        ghost = state.ghosts[0]
        ghost.edible = True
        state.player.x, state.player.y = ghost.position
        game._check_ghost_contact()
        self.assertTrue(ghost.eaten)
        self.assertEqual(state.score, 200)
        self.assertEqual(state.lives, 3)

    def test_normal_ghost_costs_a_life(self) -> None:
        game = make_game()
        state = game.state
        state.player.x, state.player.y = state.ghosts[0].position
        game._check_ghost_contact()
        self.assertEqual(state.lives, 2)
        self.assertEqual(state.player.position, state.player.spawn)

    def test_power_expiry_revives_eaten_ghost(self) -> None:
        game = make_game()
        ghost = game.state.ghosts[0]
        ghost.eaten = True
        game.state.power_time = 0.01
        game.update(0.02)
        self.assertFalse(ghost.eaten)
        self.assertEqual(ghost.position, ghost.spawn)

    def test_revived_ghost_avoids_occupied_spawn(self) -> None:
        game = make_game()
        ghost, other = game.state.ghosts[0], game.state.ghosts[1]
        ghost.spawn = other.position
        ghost.eaten = True
        game.state.power_time = 0.01
        game.update(0.02)
        positions = [g.position for g in game.state.ghosts]
        self.assertEqual(len(positions), len(set(positions)))

    def test_ghosts_never_share_a_cell(self) -> None:
        game = make_game(seed=9)
        for _ in range(3000):
            game.update(0.01)
            positions = [g.position for g in game.state.ghosts
                         if not g.eaten]
            self.assertEqual(len(positions), len(set(positions)))


class LevelTests(unittest.TestCase):

    def test_timeout_costs_one_life_and_resets_clock(self) -> None:
        game = make_game()
        game.state.remaining_time = 0.01
        game.update(0.02)
        self.assertEqual(game.state.lives, 2)
        self.assertEqual(game.state.remaining_time, 120)
        self.assertFalse(game.state.game_over)

    def test_last_life_ends_the_game(self) -> None:
        game = make_game()
        game.state.lives = 1
        game.state.remaining_time = 0.01
        game.update(0.02)
        self.assertTrue(game.state.game_over)
        self.assertTrue(game.frozen)

    def test_cheat_needs_cheat_mode(self) -> None:
        game = make_game()
        game.complete_level()
        self.assertFalse(game.state.won)

    def test_cheat_completion_wins_a_single_level_game(self) -> None:
        game = make_game()
        game.toggle_cheat()
        game.state.score = 1234
        game.complete_level()
        self.assertTrue(game.state.won)
        self.assertEqual(game.state.score, 1234)

    def test_next_level_keeps_score_and_lives(self) -> None:
        config = dict(CONFIG, level=[{"width": 15, "height": 15}] * 2)
        game = Game(config, rng=Random(0))
        game.toggle_cheat()
        game.state.score = 500
        game.state.lives = 2
        game.complete_level()
        self.assertEqual(game.state.level, 2)
        self.assertEqual(game.state.score, 500)
        self.assertEqual(game.state.lives, 2)
        self.assertTrue(game.state.cheat_mode)


class ScoreTests(unittest.TestCase):

    def test_scores_are_sorted_and_saved(self) -> None:
        with TemporaryDirectory() as directory:
            scores = HighScores(Path(directory) / "scores.json")
            scores.add("Zoe", 50)
            scores.add("Adam", 100)
            scores.add("Amy", 75)
            self.assertEqual(scores.load(),
                             [("Adam", 100), ("Amy", 75), ("Zoe", 50)])
            saved = json.loads(scores.path.read_text(encoding="utf-8"))
            self.assertEqual(saved[0], {"name": "Adam", "score": 100})

    def test_only_ten_scores_are_kept(self) -> None:
        with TemporaryDirectory() as directory:
            scores = HighScores(Path(directory) / "scores.json")
            for points in range(12):
                scores.add("Amy", points)
            self.assertEqual(len(scores.load()), 10)
            self.assertEqual(scores.load()[-1], ("Amy", 2))

    def test_bad_names_and_points_are_rejected(self) -> None:
        with TemporaryDirectory() as directory:
            scores = HighScores(Path(directory) / "scores.json")
            for name in ("", "   ", "toolongname!", "é"):
                with self.assertRaises(ValueError):
                    scores.add(name, 10)
            with self.assertRaises(ValueError):
                scores.add("Amy", -1)


class ConfigTests(unittest.TestCase):

    def test_bad_values_fall_back_to_defaults(self) -> None:
        with self.assertLogs(level="WARNING"):
            config = validate_config({"seed": "x", "level": [{"width": 99}]})
        self.assertEqual(config["seed"], 42)
        self.assertEqual(config["level"][0], {"width": 15, "height": 15})
        self.assertEqual(len(config["level"]), 10)

    def test_comments_and_relative_score_file(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text("# a comment\n" + json.dumps(CONFIG),
                            encoding="utf-8")
            with self.assertLogs(level="WARNING"):  # Only one level given.
                config = load_config(path)
            self.assertEqual(config["seed"], 123)
            self.assertEqual(config["highscore_filename"],
                             str(Path(directory).resolve()
                                 / "highscores.json"))


if __name__ == "__main__":
    unittest.main()
