"""Tabular Q-learning controller for the Pac-Man AI mode.

The agent learns which legal direction to take from experience. Its Q-table is
saved to q_table.json, so knowledge can carry across game sessions.
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

from constants import (
    CELL_SIZE,
    ENEMY_RADAR,
    MAZE_GRID_COLUMNS,
    MAZE_GRID_ROWS,
    MAZE_LEVEL_START_X,
    MAZE_LEVEL_START_Y,
)
from actors import Player, Enemy

Coordinate = tuple[float, float]
ACTIONS = (0, 90, 180, 270)  # right, up, left, down


class PacmanAI:
    """Q-learning Pac-Man agent; keeps the old PacmanAI interface."""

    def __init__(
        self,
        player: Player,
        walls: list[Coordinate],
        q_table_path: str = "q_table.json",
    ) -> None:
        self.player = player
        self.walls = set(walls)
        self.q_table_path = Path(q_table_path)
        self.nodes: set[Coordinate] = set()

        for row in range(MAZE_GRID_ROWS):
            for column in range(MAZE_GRID_COLUMNS):
                point = (
                    MAZE_LEVEL_START_X + CELL_SIZE * column,
                    MAZE_LEVEL_START_Y - CELL_SIZE * row,
                )
                if point not in self.walls:
                    self.nodes.add(point)

        self.neighbours: dict[Coordinate, list[tuple[Coordinate, int]]] = {}
        for x, y in self.nodes:
            adjacent = []
            for heading, (dx, dy) in {
                0: (1, 0),  90: (0, 1),
                180: (-1, 0), 270: (0, -1),
            }.items():
                next_point = (x + dx * CELL_SIZE, y + dy * CELL_SIZE)
                if next_point in self.nodes:
                    adjacent.append((next_point, heading))
            self.neighbours[(x, y)] = adjacent

        # Q-learning hyperparameters
        self.learning_rate = 0.15
        self.discount_factor = 0.92
        self.epsilon = 0.25
        self.epsilon_min = 0.03
        self.epsilon_decay = 0.995

        self.q_table: dict[str, dict[str, float]] = {}
        self._load_q_table()
        self.enabled = False
        self.last_target: Coordinate | None = None
        self.previous_state: str | None = None
        self.previous_action: int | None = None
        self.pending_reward = 0.0
        self._last_decision_node: Coordinate | None = None
        self._episode_finished = False

    def _load_q_table(self) -> None:
        try:
            if self.q_table_path.exists():
                data = json.loads(self.q_table_path.read_text(encoding="utf-8"))
                self.q_table = {
                    str(state): {str(action): float(value)
                                 for action, value in actions.items()}
                    for state, actions in data.items()
                }
        except (OSError, json.JSONDecodeError, TypeError, ValueError):
            # A damaged/missing table should not prevent the game from starting.
            self.q_table = {}

    def save_q_table(self) -> None:
        """Persist learned values so later games can reuse them."""
        try:
            self.q_table_path.write_text(
                json.dumps(self.q_table, indent=2), encoding="utf-8"
            )
        except OSError:
            # The game remains playable if the folder is read-only.
            pass

    def disable(self) -> None:
        """Stop autonomous control when the player takes manual control."""
        self.enabled = False
        self.save_q_table()

    def _nearest_node(self, position: Coordinate) -> Coordinate | None:
        if not self.nodes:
            return None
        return min(self.nodes, key=lambda node: math.dist(node, position))

    def _state(
        self,
        node: Coordinate,
        enemies: list[Enemy],
        pellets: set[Coordinate],
        power_pellets: set[Coordinate],
    ) -> str:
        """Compact state: cell, heading, danger, and pellet directions nearby."""
        column = round((node[0] - MAZE_LEVEL_START_X) / CELL_SIZE)
        row = round((MAZE_LEVEL_START_Y - node[1]) / CELL_SIZE)
        heading = self.player.get_heading()

        nearest_enemy = min(
            (math.dist(node, (e.xcor(), e.ycor())) for e in enemies
             if e.state != "stop"),
            default=ENEMY_RADAR * 2,
        )
        danger = 0 if nearest_enemy >= ENEMY_RADAR else (
            1 if nearest_enemy >= CELL_SIZE * 3 else (
                2 if nearest_enemy >= CELL_SIZE * 1.5 else 3
            )
        )

        # Four-bit local pellet signal: right, up, left, down.
        remaining = pellets | power_pellets
        pellet_mask = 0
        for bit, (dx, dy) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
            for distance in (1, 2, 3):
                point = (node[0] + dx * CELL_SIZE * distance,
                         node[1] + dy * CELL_SIZE * distance)
                if point in remaining:
                    pellet_mask |= 1 << bit
                    break

        return f"{row},{column},{heading},{danger},{pellet_mask}"

    def _q_values(self, state: str) -> dict[str, float]:
        return self.q_table.setdefault(
            state, {str(action): 0.0 for action in ACTIONS}
        )

    def _choose_action(self, state: str, legal_actions: list[int]) -> int:
        """Epsilon-greedy action selection balances exploration and learning."""
        if random.random() < self.epsilon:
            return random.choice(legal_actions)

        values = self._q_values(state)
        best_value = max(values.get(str(a), 0.0) for a in legal_actions)
        best_actions = [
            a for a in legal_actions
            if values.get(str(a), 0.0) == best_value
        ]
        return random.choice(best_actions)

    def _learn(
        self, next_state: str | None, reward: float, terminal: bool = False
    ) -> None:
        """Apply the Q-learning update to the previous state/action pair."""
        if self.previous_state is None or self.previous_action is None:
            self.pending_reward = 0.0
            return

        old_values = self._q_values(self.previous_state)
        action_key = str(self.previous_action)
        old_q = old_values.get(action_key, 0.0)

        if terminal or next_state is None:
            best_future_q = 0.0
        else:
            best_future_q = max(self._q_values(next_state).values(), default=0.0)

        target = reward + self.discount_factor * best_future_q
        old_values[action_key] = old_q + self.learning_rate * (target - old_q)

        self.previous_state = None
        self.previous_action = None
        self.pending_reward = 0.0

    def update(
        self,
        pellet_coords: set[Coordinate],
        power_pellet_coords: set[Coordinate],
        enemies: list[Enemy],
        reward: float = 0.0,
        terminal: bool = False,
    ) -> None:
        """Call each game frame; decisions and learning occur at cell centres."""
        if not self.enabled:
            return

        self.pending_reward += reward
        position = (self.player.xcor(), self.player.ycor())
        node = self._nearest_node(position)
        if node is None or math.dist(position, node) > self.player.move_speed:
            return

        # Avoid selecting a new action repeatedly while standing in one cell.
        if node == self._last_decision_node:
            if terminal:
                self._learn(None, self.pending_reward, terminal=True)
                self.save_q_table()
            return

        state = self._state(node, enemies, pellet_coords, power_pellet_coords)
        self._learn(state, self.pending_reward, terminal=terminal)

        legal_actions = [
            heading for _next_node, heading in self.neighbours.get(node, [])
        ]
        if not legal_actions:
            self._last_decision_node = node
            return

        action = self._choose_action(state, legal_actions)
        self.previous_state = state
        self.previous_action = action
        self.pending_reward = 0.0
        self._last_decision_node = node

        self.player.queue_direction(action)
        self.last_target = None

    def finish_episode(self, final_reward: float) -> None:
        """Finish the final transition and slowly reduce exploration."""
        if not self._episode_finished:
            self._learn(None, final_reward, terminal=True)
            self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)
            self._episode_finished = True
            self.save_q_table()
