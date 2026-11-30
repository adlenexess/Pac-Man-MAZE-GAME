"""Turtle graphics renderer for the Pac-Man maze, collectibles, and HUD."""
from __future__ import annotations

import turtle

from constants import (
    CELL_SIZE,
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    SCORE_ROWS,
    MAZE_LEVEL_START_X,
    MAZE_LEVEL_START_Y,
)
from mazes import maze_level_1, calculate_maze_data

Coordinate = tuple[float, float]


class Wall:
    """Draw and expose the maze wall coordinates."""

    def __init__(self) -> None:
        self.pen = turtle.Turtle(visible=False)
        self.pen.speed(0)
        self.pen.penup()
        self.pen.shape("square")
        self.pen.color("#183a8f")
        self.pen.shapesize(CELL_SIZE / 20, CELL_SIZE / 20)
        self.walls, _pellets, _power_pellets = calculate_maze_data(maze_level_1)

    def draw(self) -> None:
        for x, y in self.walls:
            self.pen.goto(x, y)
            self.pen.stamp()


class Pellet:
    """Draw normal pellets and retain their stamp IDs by maze coordinate."""

    def __init__(self) -> None:
        self.pen = turtle.Turtle(visible=False)
        self.pen.speed(0)
        self.pen.penup()
        self.pen.shape("circle")
        self.pen.color("#ffe8a3")
        self.pen.shapesize(0.16, 0.16)
        _walls, self.pellets, _power_pellets = calculate_maze_data(maze_level_1)
        self.stamps: dict[Coordinate, int] = {}

    def draw(self) -> None:
        for coordinate in self.pellets:
            self.pen.goto(*coordinate)
            self.stamps[coordinate] = self.pen.stamp()

    def clearstamp(self, stamp_id: int) -> None:
        self.pen.clearstamp(stamp_id)


class PowerPellet:
    """Draw larger power pellets and retain their stamp IDs."""

    def __init__(self) -> None:
        self.pen = turtle.Turtle(visible=False)
        self.pen.speed(0)
        self.pen.penup()
        self.pen.shape("circle")
        self.pen.color("white")
        self.pen.shapesize(0.42, 0.42)
        _walls, _pellets, self.power_pellets = calculate_maze_data(maze_level_1)
        self.stamps: dict[Coordinate, int] = {}

    def draw(self) -> None:
        for coordinate in self.power_pellets:
            self.pen.goto(*coordinate)
            self.stamps[coordinate] = self.pen.stamp()

    def clearstamp(self, stamp_id: int) -> None:
        self.pen.clearstamp(stamp_id)


class UiPen:
    """Draw the HUD and update score/lives information."""

    def __init__(self) -> None:
        self.pen = turtle.Turtle(visible=False)
        self.pen.speed(0)
        self.pen.penup()
        self.pen.color("white")

    def draw_ui_area(self) -> None:
        top = SCREEN_HEIGHT / 2
        bottom = top - SCORE_ROWS * CELL_SIZE
        self.pen.pensize(2)
        self.pen.color("#3455a4")
        self.pen.goto(-SCREEN_WIDTH / 2 + 8, bottom)
        self.pen.pendown()
        self.pen.goto(SCREEN_WIDTH / 2 - 8, bottom)
        self.pen.penup()
        self.pen.color("white")
        self.pen.goto(-SCREEN_WIDTH / 2 + 18, top - 42)
        self.pen.write("PAC-MAN", font=("Arial", 16, "bold"))

    def _write_hud(self, text: str, x: float, y: float) -> None:
        self.pen.clear()
        self.pen.color("white")
        self.pen.goto(x, y)
        self.pen.write(text, font=("Arial", 12, "bold"))

    def write_score(self, score: int, lives: int, pellets: dict, power_pellets: dict) -> None:
        remaining = len(pellets) + len(power_pellets)
        self._write_hud(
            f"SCORE: {score}     REMAINING: {remaining}",
            -SCREEN_WIDTH / 2 + 170,
            SCREEN_HEIGHT / 2 - 40,
        )

    def write_lives(self, lives: int, pellets: dict, power_pellets: dict) -> None:
        self._write_hud(
            f"LIVES: {lives}",
            SCREEN_WIDTH / 2 - 150,
            SCREEN_HEIGHT / 2 - 40,
        )
