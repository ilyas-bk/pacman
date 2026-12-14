"""Real Pac-Man rules: movement, ghosts, food, levels, and results.

The display calls the public methods below and reads ``state`` and ``maze``.
Only this module changes positions, removes food, or adds points.
"""

from math import isfinite
from random import Random

from src.display.maze import DIRECTIONS, MazeGrid, generate_maze

from .layout import create_level
from .models import OPPOSITE_DIRECTIONS, GameState, GhostMode, Position
from .pathing import distance_map


PLAYER_STEP_SECONDS = 0.16
GHOST_STEP_SECONDS = 0.24
POWER_SECONDS = 6.0
SCATTER_SECONDS = 7.0
FOLLOW_SECONDS = 20.0
MAX_SIMULATED_SECONDS = 0.5
TIME_EPSILON = 1e-9


class Backend:
    """Run one Pac-Man game from the checked configuration."""

    def __init__(self, config: dict, *, rng: Random | None = None) -> None:
        self._levels = config["level"]
        if not self._levels:
            raise ValueError("The game needs at least one level.")

        self._level_max_time = float(config.get("level_max_time", 90))
        self._base_seed = int(config.get("seed", 42))
        self._points_per_pacgum = int(config.get("points_per_pacgum", 10))
        self._points_per_super_pacgum = int(
            config.get("points_per_super_pacgum", 50),
        )
        self._points_per_ghost = int(config.get("points_per_ghost", 200))
        self._lives = int(config.get("lives", 3))
        self._rng = rng if rng is not None else Random()

        self._level_index = 0
        self._player_elapsed = 0.0
        self._ghost_elapsed = 0.0
        self._desired_direction: str | None = None
        self._moving = False
        self._mode = GhostMode.SCATTERED
        self._mode_remaining = SCATTER_SECONDS
        self._maze: MazeGrid
        self._state = self._build_state(
            self._level_index,
            score=0,
            lives=self._lives,
            cheat_mode=False,
        )

    @property
    def state(self) -> GameState:
        """Return the values the display reads this frame."""
        return self._state

    @property
    def maze(self) -> MazeGrid:
        """Return the current level's maze."""
        return self._maze

    @property
    def level_index(self) -> int:
        """Return the current level's zero-based index."""
        return self._level_index

    @property
    def ghost_mode(self) -> GhostMode:
        """Return the behaviour the ghosts are using now."""
        return self._mode

    def request_direction(self, direction: str) -> None:
        """Remember the player's turn request and apply it when possible."""
        if direction not in DIRECTIONS:
            raise ValueError("Direction must be up, right, down, or left.")
        if self._is_frozen():
            return
        self._desired_direction = direction
        self._moving = True

    def update(self, elapsed_seconds: float) -> None:
        """Advance the game by the time since the previous frame."""
        if not isfinite(elapsed_seconds) or elapsed_seconds < 0:
            raise ValueError("Elapsed time must be finite and non-negative.")
        if self._is_frozen():
            return

        state = self._state
        state.remaining_time = max(
            0.0, state.remaining_time - elapsed_seconds,
        )
        if state.remaining_time <= TIME_EPSILON:
            self._handle_timeout()
            return

        simulated = min(elapsed_seconds, MAX_SIMULATED_SECONDS)
        # Expire old power for time we do not simulate on a slow frame.
        self._advance_power(elapsed_seconds - simulated)

        remaining = simulated
        while remaining > TIME_EPSILON:
            step = self._next_step(remaining)
            self._player_elapsed += step
            self._ghost_elapsed += step
            self._advance_power(step)
            self._advance_mode(step)
            remaining -= step

            if self._player_elapsed + TIME_EPSILON >= PLAYER_STEP_SECONDS:
                self._player_elapsed = max(
                    0.0, self._player_elapsed - PLAYER_STEP_SECONDS,
                )
                self._step_player()
                if self._state.status.game_over:
                    return
                if self._level_is_clear():
                    self._finish_level()
                    return

            if self._ghost_elapsed + TIME_EPSILON >= GHOST_STEP_SECONDS:
                self._ghost_elapsed = max(
                    0.0, self._ghost_elapsed - GHOST_STEP_SECONDS,
                )
                self._step_ghosts()
                if self._state.status.game_over:
                    return

    def toggle_pause(self) -> None:
        """Pause or resume the current game."""
        status = self._state.status
        if status.game_over or status.won or status.level_complete:
            return
        status.paused = not status.paused
        status.screen = "paused" if status.paused else "playing"
        self._player_elapsed = 0.0
        self._ghost_elapsed = 0.0

    def request_cheat(self, action: str) -> None:
        """Apply a cheat action only when cheat mode allows it."""
        if self._is_frozen():
            return
        if action == "toggle_mode":
            self._state.cheat_mode = not self._state.cheat_mode
        elif action == "complete_level":
            if self._state.cheat_mode:
                self._state.pacgums.clear()
                self._state.super_pacgums.clear()
                self._finish_level()
        else:
            raise ValueError("Unknown cheat action: " + action)

    def _build_state(
            self,
            level_index: int,
            *,
            score: int,
            lives: int,
            cheat_mode: bool,
    ) -> GameState:
        """Generate one level and place its characters and food."""
        level = self._levels[level_index]
        seed = self._seed_for_level(level_index)
        maze = generate_maze(
            width=level["width"],
            height=level["height"],
            seed=seed,
        )
        player, ghosts, pacgums, super_pacgums = create_level(maze)
        self._maze = maze
        return GameState(
            maze=maze.cells,
            player=player,
            ghosts=ghosts,
            pacgums=pacgums,
            super_pacgums=super_pacgums,
            score=score,
            lives=lives,
            level=level_index + 1,
            remaining_time=self._level_max_time,
            cheat_mode=cheat_mode,
        )

    def _seed_for_level(self, level_index: int) -> int:
        """Repeat level one with the config seed; randomise later levels."""
        if level_index == 0:
            return self._base_seed
        return self._rng.randrange(1, 1_000_000_000)

    def _next_step(self, remaining: float) -> float:
        """Return the time until the next movement or timer event."""
        player_wait = max(
            0.0, PLAYER_STEP_SECONDS - self._player_elapsed,
        )
        ghost_wait = max(
            0.0, GHOST_STEP_SECONDS - self._ghost_elapsed,
        )
        step = min(remaining, player_wait, ghost_wait)
        power = self._state.power_time_remaining
        if power > TIME_EPSILON:
            step = min(step, power)
        else:
            step = min(step, self._mode_remaining)
        return max(step, TIME_EPSILON)

    def _step_player(self) -> None:
        """Try the requested turn, otherwise keep going straight."""
        if not self._moving:
            return
        player = self._state.player
        desired = self._desired_direction
        direction = None
        if desired is not None and self._maze.can_move(
                player.position, desired,
        ):
            direction = desired
            self._desired_direction = None
        elif self._maze.can_move(player.position, player.direction):
            direction = player.direction
        if direction is None:
            return

        change_x, change_y, _, _ = DIRECTIONS[direction]
        player.direction = direction
        player.x += change_x
        player.y += change_y
        self._collect_food()
        self._resolve_ghost_contact()

    def _step_ghosts(self) -> None:
        """Move every ghost once, then check whether one caught the player."""
        state = self._state
        distances = distance_map(self._maze, state.player.position)
        occupied = {
            ghost.position for ghost in state.ghosts if not ghost.eaten
        }
        for ghost in state.ghosts:
            if ghost.eaten:
                continue
            blocked = occupied - {ghost.position}
            direction = ghost.choose_direction(
                self._maze, distances, self._rng, blocked,
            )
            if direction is None:
                continue
            change_x, change_y, _, _ = DIRECTIONS[direction]
            ghost.direction = direction
            occupied.discard(ghost.position)
            ghost.x += change_x
            ghost.y += change_y
            occupied.add(ghost.position)
        self._resolve_ghost_contact()

    def _collect_food(self) -> None:
        """Remove food under the player and add its points."""
        state = self._state
        position = state.player.position
        if position in state.pacgums:
            state.pacgums.remove(position)
            state.score += self._points_per_pacgum
        if position in state.super_pacgums:
            state.super_pacgums.remove(position)
            state.score += self._points_per_super_pacgum
            self._start_power()

    def _start_power(self) -> None:
        """Make the ghosts edible and turn them around."""
        state = self._state
        state.power_time_remaining = POWER_SECONDS
        for ghost in state.ghosts:
            if ghost.eaten:
                continue
            ghost.edible = True
            reverse = OPPOSITE_DIRECTIONS.get(ghost.direction)
            if reverse is not None:
                ghost.direction = reverse

    def _advance_power(self, elapsed_seconds: float) -> None:
        """Count down the power time and revive ghosts when it ends."""
        state = self._state
        if state.power_time_remaining <= 0:
            return
        state.power_time_remaining = max(
            0.0, state.power_time_remaining - elapsed_seconds,
        )
        if state.power_time_remaining <= TIME_EPSILON:
            state.power_time_remaining = 0.0
            self._revive_ghosts()

    def _revive_ghosts(self) -> None:
        """Return eaten ghosts without placing two on the same cell."""
        state = self._state
        occupied = {
            ghost.position for ghost in state.ghosts if not ghost.eaten
        }
        reserved = occupied | {state.player.position}
        for ghost in state.ghosts:
            ghost.edible = False
            if not ghost.eaten:
                continue
            target = ghost.spawn if ghost.spawn is not None else ghost.position
            cell = target
            if cell in reserved:
                cell = self._nearest_free_cell(target, reserved)
            ghost.x, ghost.y = cell
            ghost.eaten = False
            occupied.add(cell)
            reserved.add(cell)

    def _nearest_free_cell(
            self,
            target: Position,
            occupied: set[Position],
    ) -> Position:
        """Find the closest open cell that no ghost or the player uses."""
        free_cells = [
            (x, y)
            for y in range(self._maze.height)
            for x in range(self._maze.width)
            if self._maze.is_open((x, y)) and (x, y) not in occupied
        ]
        if not free_cells:
            return target
        return min(
            free_cells,
            key=lambda position: (
                abs(position[0] - target[0])
                + abs(position[1] - target[1]),
                position[1],
                position[0],
            ),
        )

    def _advance_mode(self, elapsed_seconds: float) -> None:
        """Alternate the whole ghost team between scattered and following."""
        if self._state.power_time_remaining > TIME_EPSILON:
            return
        self._mode_remaining -= elapsed_seconds
        while self._mode_remaining <= TIME_EPSILON:
            if self._mode is GhostMode.SCATTERED:
                self._mode = GhostMode.FOLLOWING
                self._mode_remaining += FOLLOW_SECONDS
            else:
                self._mode = GhostMode.SCATTERED
                self._mode_remaining += SCATTER_SECONDS
            self._apply_mode()

    def _apply_mode(self) -> None:
        """Give every ghost the new behaviour and make it turn back."""
        for ghost in self._state.ghosts:
            ghost.mode = self._mode
            reverse = OPPOSITE_DIRECTIONS.get(ghost.direction)
            if reverse is not None:
                ghost.direction = reverse

    def _resolve_ghost_contact(self) -> None:
        """Eat edible ghosts, or lose one life to a normal ghost."""
        state = self._state
        position = state.player.position
        for ghost in state.ghosts:
            if ghost.eaten or ghost.position != position:
                continue
            if ghost.edible:
                ghost.eaten = True
                ghost.edible = False
                state.score += self._points_per_ghost
            else:
                self._lose_life()
                return

    def _lose_life(self) -> None:
        """Keep score and food, but restart the characters."""
        state = self._state
        state.lives = max(0, state.lives - 1)
        self._restart_characters()
        if state.lives == 0:
            state.status.game_over = True
            state.status.screen = "game_over"

    def _restart_characters(self) -> None:
        """Put the player and ghosts back at their starting cells."""
        state = self._state
        state.power_time_remaining = 0.0
        state.player.reset()
        for ghost in state.ghosts:
            ghost.reset()
        self._player_elapsed = 0.0
        self._ghost_elapsed = 0.0
        self._desired_direction = None
        self._moving = False
        self._mode = GhostMode.SCATTERED
        self._mode_remaining = SCATTER_SECONDS

    def _handle_timeout(self) -> None:
        """Charge one life when the level clock runs out."""
        state = self._state
        self._lose_life()
        if not state.status.game_over:
            state.remaining_time = self._level_max_time

    def _level_is_clear(self) -> bool:
        """Return whether both food sets are empty."""
        state = self._state
        return not state.pacgums and not state.super_pacgums

    def _finish_level(self) -> None:
        """Start the next level, keeping score, lives, and cheat mode."""
        state = self._state
        state.status.level_complete = True
        state.power_time_remaining = 0.0

        if self._level_index >= len(self._levels) - 1:
            state.status.won = True
            state.status.screen = "victory"
            return

        self._level_index += 1
        self._state = self._build_state(
            self._level_index,
            score=state.score,
            lives=state.lives,
            cheat_mode=state.cheat_mode,
        )
        self._player_elapsed = 0.0
        self._ghost_elapsed = 0.0
        self._desired_direction = None
        self._moving = False
        self._mode = GhostMode.SCATTERED
        self._mode_remaining = SCATTER_SECONDS

    def _is_frozen(self) -> bool:
        """Return whether the backend must ignore updates and input."""
        status = self._state.status
        return (status.paused or status.game_over or status.won
                or status.level_complete)
