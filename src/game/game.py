"""The Pac-Man rules: movement, food, ghosts, lives, levels, and time.

The UI calls the public methods and reads ``game.state``. Nothing else
changes the state.
"""

from dataclasses import dataclass
from math import isfinite
from random import Random

from src.config import Config

from .characters import Ghost, GhostMode, Player
from .level import create_level, distance_map, nearest
from .maze import DIRECTIONS, MazeGrid, Position, generate_maze


PLAYER_STEP_SECONDS = 0.16
GHOST_STEP_SECONDS = 0.24
POWER_SECONDS = 6.0
SCATTER_SECONDS = 7.0
FOLLOW_SECONDS = 20.0
MAX_FRAME_SECONDS = 0.5  # A slow frame never moves characters further.


@dataclass
class GameState:
    """Everything the UI needs to draw the current moment."""

    maze: MazeGrid
    player: Player
    ghosts: list[Ghost]
    pacgums: set[Position]
    super_pacgums: set[Position]
    level: int
    score: int
    lives: int
    remaining_time: float
    cheat_mode: bool = False
    power_time: float = 0.0
    paused: bool = False
    game_over: bool = False
    won: bool = False


class Game:
    """One Pac-Man game, from level one until it is won or lost."""

    # Set by _reset_timers() at the start of every level and life.
    player_timer: float
    ghost_timer: float
    wanted_direction: str | None
    moving: bool
    ghost_mode: GhostMode
    mode_time_left: float

    def __init__(self, config: Config, rng: Random | None = None) -> None:
        self.config = config
        self.rng = rng or Random()
        self.level_index = 0
        self.state = self._build_level(
            score=0, lives=config["lives"], cheat_mode=False,
        )

    @property
    def frozen(self) -> bool:
        """While frozen, time stops and movement keys are ignored."""
        return self.state.paused or self.state.game_over or self.state.won

    # ----- Actions the UI can ask for -----

    def request_direction(self, direction: str) -> None:
        """Remember a turn; the player takes it at the next open corner."""
        if direction not in DIRECTIONS:
            raise ValueError("Direction must be up, right, down, or left.")
        if not self.frozen:
            self.wanted_direction = direction
            self.moving = True

    def toggle_pause(self) -> None:
        if not self.state.game_over and not self.state.won:
            self.state.paused = not self.state.paused

    def toggle_cheat(self) -> None:
        if not self.frozen:
            self.state.cheat_mode = not self.state.cheat_mode

    def complete_level(self) -> None:
        """Cheat: skip to the next level when cheat mode is on."""
        if not self.frozen and self.state.cheat_mode:
            self._next_level()

    def update(self, seconds: float) -> None:
        """Advance the game by the time since the previous frame."""
        if not isfinite(seconds) or seconds < 0:
            raise ValueError("Elapsed time must be finite and non-negative.")
        if self.frozen:
            return
        seconds = min(seconds, MAX_FRAME_SECONDS)
        state = self.state

        state.remaining_time -= seconds
        if state.remaining_time <= 0:
            self._lose_life()
            if not state.game_over:
                state.remaining_time = self.config["level_max_time"]
            return

        self._tick_power(seconds)
        self._tick_ghost_mode(seconds)

        self.player_timer += seconds
        while self.player_timer >= PLAYER_STEP_SECONDS:
            self.player_timer -= PLAYER_STEP_SECONDS
            self._step_player()
            if self.frozen or self.state is not state:  # Ended or new level.
                return

        self.ghost_timer += seconds
        while self.ghost_timer >= GHOST_STEP_SECONDS:
            self.ghost_timer -= GHOST_STEP_SECONDS
            self._step_ghosts()
            if self.frozen:
                return

    # ----- Levels and lives -----

    def _build_level(
            self, score: int, lives: int, cheat_mode: bool,
    ) -> GameState:
        """Generate the current level. Level one always uses the seed."""
        size = self.config["level"][self.level_index]
        seed = self.config["seed"]
        if self.level_index > 0:
            seed = self.rng.randrange(1, 1_000_000_000)
        maze = generate_maze(size["width"], size["height"], seed)
        player, ghosts, pacgums, super_pacgums = create_level(maze)
        self._reset_timers()
        return GameState(
            maze=maze,
            player=player,
            ghosts=ghosts,
            pacgums=pacgums,
            super_pacgums=super_pacgums,
            level=self.level_index + 1,
            score=score,
            lives=lives,
            remaining_time=self.config["level_max_time"],
            cheat_mode=cheat_mode,
        )

    def _reset_timers(self) -> None:
        self.player_timer = 0.0
        self.ghost_timer = 0.0
        self.wanted_direction = None
        self.moving = False  # The player waits for the first arrow key.
        self.ghost_mode = GhostMode.SCATTERED
        self.mode_time_left = SCATTER_SECONDS

    def _next_level(self) -> None:
        """Keep score, lives, and cheat mode; win after the last level."""
        state = self.state
        if self.level_index == len(self.config["level"]) - 1:
            state.power_time = 0.0
            state.won = True
            return
        self.level_index += 1
        self.state = self._build_level(
            state.score, state.lives, state.cheat_mode,
        )

    def _lose_life(self) -> None:
        """Keep score and food, but send everyone back to the start."""
        state = self.state
        state.lives = max(0, state.lives - 1)
        state.game_over = state.lives == 0
        state.power_time = 0.0
        state.player.reset()
        for ghost in state.ghosts:
            ghost.reset()
        self._reset_timers()

    # ----- Movement -----

    def _step_player(self) -> None:
        """Take the wanted turn if possible, otherwise keep going."""
        if not self.moving:
            return
        state = self.state
        player = state.player
        wanted = self.wanted_direction
        if wanted and state.maze.can_move(player.position, wanted):
            player.direction = wanted
            self.wanted_direction = None
        if not state.maze.can_move(player.position, player.direction):
            return

        player.move(player.direction)
        self._eat_food()
        self._check_ghost_contact()
        if not state.pacgums and not state.super_pacgums:
            self._next_level()

    def _step_ghosts(self) -> None:
        """Move every ghost once. Two ghosts never share a cell."""
        state = self.state
        distances = distance_map(state.maze, state.player.position)
        active = [ghost for ghost in state.ghosts if not ghost.eaten]
        occupied = {ghost.position for ghost in active}
        for ghost in active:
            occupied.discard(ghost.position)
            direction = ghost.choose_direction(
                state.maze, distances, self.rng, blocked=occupied,
            )
            if direction is not None:
                ghost.move(direction)
            occupied.add(ghost.position)
        self._check_ghost_contact()

    # ----- Food, power, and ghosts -----

    def _eat_food(self) -> None:
        state = self.state
        position = state.player.position
        if position in state.pacgums:
            state.pacgums.remove(position)
            state.score += self.config["points_per_pacgum"]
        if position in state.super_pacgums:
            state.super_pacgums.remove(position)
            state.score += self.config["points_per_super_pacgum"]
            state.power_time = POWER_SECONDS
            for ghost in state.ghosts:
                if not ghost.eaten:
                    ghost.edible = True
                    ghost.turn_around()

    def _check_ghost_contact(self) -> None:
        """Eat edible ghosts, or lose a life to a normal one."""
        state = self.state
        for ghost in state.ghosts:
            if ghost.eaten or ghost.position != state.player.position:
                continue
            if ghost.edible:
                ghost.eaten = True
                ghost.edible = False
                state.score += self.config["points_per_ghost"]
            else:
                self._lose_life()
                return

    def _tick_power(self, seconds: float) -> None:
        """Count down the super-pacgum power; bring ghosts back at zero."""
        state = self.state
        if state.power_time <= 0:
            return
        state.power_time -= seconds
        if state.power_time > 0:
            return
        state.power_time = 0.0
        taken = {g.position for g in state.ghosts if not g.eaten}
        taken.add(state.player.position)
        for ghost in state.ghosts:
            ghost.edible = False
            if ghost.eaten:
                cell = ghost.spawn
                if cell in taken:
                    free = set(state.maze.open_cells()) - taken
                    cell = nearest(free, ghost.spawn) or ghost.spawn
                ghost.x, ghost.y = cell
                ghost.eaten = False
                taken.add(cell)

    def _tick_ghost_mode(self, seconds: float) -> None:
        """Switch all ghosts between scattered and following (paused
        while the power is active). Every switch turns the ghosts around."""
        if self.state.power_time > 0:
            return
        self.mode_time_left -= seconds
        if self.mode_time_left > 0:
            return
        if self.ghost_mode is GhostMode.SCATTERED:
            self.ghost_mode = GhostMode.FOLLOWING
            self.mode_time_left += FOLLOW_SECONDS
        else:
            self.ghost_mode = GhostMode.SCATTERED
            self.mode_time_left += SCATTER_SECONDS
        for ghost in self.state.ghosts:
            ghost.mode = self.ghost_mode
            ghost.turn_around()
