"""Temporary movement and food rules for checking the display."""

from collections.abc import Sequence
from copy import deepcopy
from math import isfinite
from random import Random

from src.display.maze import DIRECTIONS, MazeGrid

from .mock_data import BackendTestState


MOVE_INTERVAL = 0.2
GHOST_MOVE_INTERVAL = 0.4
POWER_DURATION = 6.0
TIME_EPSILON = 1e-9


class MockBackend:
    """Run a small food-and-ghost demo, not the team's final game backend.

    Ghosts wander through open passages. A super-pacgum freezes them and
    makes them edible for six seconds. Clearing all food advances levels.
    Normal ghosts take one life; zero lives stops play with game over.
    """

    def __init__(
            self,
            states: Sequence[BackendTestState],
            *,
            points_per_pacgum: int = 10,
            points_per_super_pacgum: int = 50,
            points_per_ghost: int = 200,
    ) -> None:
        if not states:
            raise ValueError("The test backend needs at least one state.")
        self._states = list(states)
        # Keep fresh boards for normal progression.
        self._initial_states = deepcopy(self._states)
        self._level_index = 0
        self._direction: str | None = None
        self._movement_elapsed = 0.0
        self._ghost_elapsed = 0.0
        self._ghost_previous: dict[int, tuple[int, int]] = {}
        self._player_spawns = [
            (state.player.x, state.player.y, state.player.direction)
            for state in self._states
        ]
        self._ghost_spawns = [
            [(ghost.x, ghost.y) for ghost in state.ghosts]
            for state in self._states
        ]
        self._random = Random(0)
        self._points_per_pacgum = points_per_pacgum
        self._points_per_super_pacgum = points_per_super_pacgum
        self._points_per_ghost = points_per_ghost

    @property
    def level_index(self) -> int:
        """Return the selected test level's zero-based index."""
        return self._level_index

    @property
    def state(self) -> BackendTestState:
        """Return the current values for the display to read."""
        return self._states[self._level_index]

    @property
    def maze(self) -> MazeGrid:
        """Give the display the current maze, not a level-list index."""
        grid = self.state.maze_grid
        if grid is None:
            raise ValueError("The demo needs a generated maze.")
        return grid

    def request_cheat(self, action: str) -> None:
        """Apply demo cheats here, never inside the display."""
        if self._is_frozen():
            return
        if action == "toggle_mode":
            self.state.cheat_mode = not self.state.cheat_mode
        elif action == "complete_level":
            if self.state.cheat_mode:
                self.state.pacgums.clear()
                self.state.super_pacgums.clear()
                self._complete_level()
        else:
            raise ValueError("Unknown cheat action: " + action)

    def update(self, elapsed_seconds: float) -> None:
        """Advance active play; keep food and timers in this backend."""
        if not isfinite(elapsed_seconds) or elapsed_seconds < 0:
            raise ValueError("Elapsed time must be finite and non-negative.")
        if self._is_frozen():
            return
        state = self.state
        state.remaining_time = max(0.0, state.remaining_time - elapsed_seconds)
        # Bound movement after a stalled frame, but still expire old powers.
        simulated_time = min(elapsed_seconds, MOVE_INTERVAL * 4)
        self._advance_power(elapsed_seconds - simulated_time)
        self._collect_food()
        if self._resolve_ghost_contact():
            return
        if self._complete_level():
            return
        self._advance_world(simulated_time)

    def request_direction(self, direction: str) -> None:
        """Remember input; only the test backend moves the player."""
        if direction not in DIRECTIONS:
            raise ValueError("Direction must be up, right, down, or left.")
        if self._is_frozen():
            return
        if self.state.maze_grid is None:
            raise ValueError("Test movement needs a generated sample maze.")
        if direction != self._direction:
            self._movement_elapsed = 0.0
        self._direction = direction
        self.state.player.direction = direction

    def toggle_pause(self) -> None:
        """Pause or continue the sample without changing an ended game."""
        status = self.state.status
        if status.game_over or status.won or status.level_complete:
            return
        status.paused = not status.paused
        status.screen = "paused" if status.paused else "playing"
        self._movement_elapsed = 0.0

    def _is_frozen(self) -> bool:
        status = self.state.status
        return (status.paused or status.game_over or status.won
                or status.level_complete)

    def _advance_world(self, remaining: float) -> None:
        """Handle steps and power expiry in time order."""
        while remaining > TIME_EPSILON:
            powered = self.state.power_time_remaining > 0
            player_due = float("inf")
            if self._direction is not None:
                player_due = max(0.0, MOVE_INTERVAL - self._movement_elapsed)
            ghost_due = float("inf")
            if not powered:
                ghost_due = max(0.0, GHOST_MOVE_INTERVAL - self._ghost_elapsed)
            power_due = (self.state.power_time_remaining if powered
                         else float("inf"))
            step = min(remaining, player_due, ghost_due, power_due)
            self._advance_power(step)
            # Collect food before a simultaneous ghost step or collision.
            if self._move_player(step):
                return
            if self._complete_level():
                return
            if not powered:
                self._move_ghosts(step)
            if self._resolve_ghost_contact():
                return
            remaining -= step

    def _move_player(self, elapsed_seconds: float) -> bool:
        """Use the maze wall checker; return True if this step loses a life."""
        direction = self._direction
        grid = self.state.maze_grid
        if direction is None or grid is None:
            return False
        self._movement_elapsed += elapsed_seconds
        player = self.state.player
        change_x, change_y, _, _ = DIRECTIONS[direction]
        while self._movement_elapsed + TIME_EPSILON >= MOVE_INTERVAL:
            if not grid.can_move((player.x, player.y), direction):
                self._movement_elapsed = 0.0
                break
            player.x += change_x
            player.y += change_y
            self._movement_elapsed = max(
                0.0, self._movement_elapsed - MOVE_INTERVAL,
            )
            self._collect_food()
            if self._resolve_ghost_contact():
                return True
            if not self.state.pacgums and not self.state.super_pacgums:
                break
        return False

    def _move_ghosts(self, elapsed_seconds: float) -> None:
        """Wander through legal passages, avoiding an immediate U-turn."""
        grid = self.state.maze_grid
        if grid is None or self.state.power_time_remaining > 0:
            return
        self._ghost_elapsed += elapsed_seconds
        if self._ghost_elapsed + TIME_EPSILON < GHOST_MOVE_INTERVAL:
            return
        self._ghost_elapsed = max(0.0,
                                  self._ghost_elapsed - GHOST_MOVE_INTERVAL)
        for index, ghost in enumerate(self.state.ghosts):
            if ghost.eaten:
                continue
            position = ghost.x, ghost.y
            moves = grid.available_moves(position)
            forward = [move for move in moves
                       if move[1] != self._ghost_previous.get(index)]
            if moves:
                _, destination = self._random.choice(forward or moves)
                ghost.x, ghost.y = destination
                self._ghost_previous[index] = position

    def _collect_food(self) -> None:
        """Remove each touched dot once and refresh power after a big dot."""
        state = self.state
        position = state.player.x, state.player.y
        if position in state.pacgums:
            state.pacgums.remove(position)
            state.score += self._points_per_pacgum
        if position in state.super_pacgums:
            state.super_pacgums.remove(position)
            state.score += self._points_per_super_pacgum
            state.power_time_remaining = POWER_DURATION
            self._ghost_elapsed = 0.0
            for ghost in state.ghosts:
                ghost.edible = not ghost.eaten

    def _resolve_ghost_contact(self) -> bool:
        """Eat blue ghosts or lose one life per contact event."""
        player = self.state.player
        touching = [
            ghost for ghost in self.state.ghosts
            if not ghost.eaten
            and (ghost.x, ghost.y) == (player.x, player.y)
        ]
        if any(not ghost.edible for ghost in touching):
            self._lose_life()
            return True
        for ghost in touching:
            ghost.eaten = True
            ghost.edible = False
            self.state.score += self._points_per_ghost
        return False

    def _lose_life(self) -> None:
        """Keep score and food; reset characters or stop at zero lives."""
        state = self.state
        state.lives = max(0, state.lives - 1)
        self._clear_power()
        self._stop_movement()
        if state.lives == 0:
            state.status.game_over = True
            state.status.screen = "game_over"
            return
        player = state.player
        player.x, player.y, player.direction = self._player_spawns[
            self._level_index
        ]
        for ghost, spawn in zip(
                state.ghosts, self._ghost_spawns[self._level_index]):
            ghost.x, ghost.y = spawn

    def _advance_power(self, elapsed_seconds: float) -> None:
        """End the freeze and respawn eaten ghosts when power runs out."""
        state = self.state
        if state.power_time_remaining <= 0:
            return
        state.power_time_remaining = max(
            0.0, state.power_time_remaining - elapsed_seconds,
        )
        if state.power_time_remaining > TIME_EPSILON:
            return
        self._clear_power()

    def _clear_power(self) -> None:
        """Restore normal ghosts on power expiry or a completed level."""
        state = self.state
        state.power_time_remaining = 0.0
        for ghost, spawn in zip(
                state.ghosts, self._ghost_spawns[self._level_index]):
            ghost.edible = False
            if ghost.eaten:
                ghost.x, ghost.y = spawn
                ghost.eaten = False
        self._ghost_previous.clear()

    def _complete_level(self) -> bool:
        """Clear a board only when both food sets are empty, not by score."""
        state = self.state
        if state.pacgums or state.super_pacgums:
            return False
        state.status.level_complete = True
        self._clear_power()
        self._stop_movement()
        if self._level_index == len(self._states) - 1:
            state.status.won = True
            state.status.screen = "victory"
            return True

        state.status.screen = "level_complete"
        self._level_index += 1
        next_state = deepcopy(self._initial_states[self._level_index])
        self._states[self._level_index] = next_state
        next_state.level = self._level_index + 1
        next_state.score = state.score
        next_state.lives = state.lives
        next_state.cheat_mode = state.cheat_mode
        # Power never carries to another board; the new clock starts fresh.
        self._clear_power()
        return True

    def _stop_movement(self) -> None:
        self._direction = None
        self._movement_elapsed = 0.0
        self._ghost_elapsed = 0.0
        self._ghost_previous.clear()
