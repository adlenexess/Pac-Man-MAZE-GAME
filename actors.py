"""
this file contains the player and the enemy
this includes the movement, collision and all functions for the moving
game characters.
"""

import random
import turtle

from constants import (
    CELL_SIZE,
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    PLAYER_MOVE_SPEED,
    SCORE_ROWS,
    ENEMY_MOVE_SPEED,
    POWER_PELLET_SPEED,
    ENEMY_RADAR,
)

Coordinate = tuple[float, float]


class Actor(turtle.Turtle):
    "General blueprint for all actors"
    def __init__(self)-> None:
        super().__init__()
        self.hideturtle()
        self.penup()
        self.speed(0)

    def get_heading(self)-> int:
        return round(self.heading())

    def _cell_is_wall(self, x: float, y: float, walls: list[Coordinate]) -> bool:
        rounded_x = round(x)
        rounded_y = round(y)
        for wall_x, wall_y in walls:
            if round(wall_x) == rounded_x and round(wall_y) == rounded_y:
                return True
        return False

    def _snap_to_grid(self)-> None:
        "Keep movement aligned to the maze grid for smoother turns"
        heading = self.get_heading()
        if heading in (0, 180):
            self.sety(round(self.ycor()))
        else:
            self.setx(round(self.xcor()))


class Player(Actor):
    "Pac-Man player"
    def __init__(self, walls: list[Coordinate])-> None:
        super().__init__()
        self.showturtle()
        self.shape("circle")
        self.shapesize(1.4)
        self.pencolor("white")
        self.fillcolor("yellow")
        self.state = "stop"
        self.default_move_speed = PLAYER_MOVE_SPEED
        self.move_speed = PLAYER_MOVE_SPEED
        self.lives = 3
        self.score = 0
        self.walls = walls
        self.next_heading: int | None = None

    def queue_direction(self, heading: int)-> None:
        "Store the direction the player wants to move next"
        self.next_heading = heading
        self.state = "move"

    def try_turn(self)-> None:
        "Apply a queued turn when the player is aligned with the grid"
        if self.next_heading is None:
            return

        aligned_x = abs(self.xcor() - round(self.xcor())) < self.move_speed
        aligned_y = abs(self.ycor() - round(self.ycor())) < self.move_speed

        if self.next_heading in (0, 180) and aligned_y:
            self.setheading(self.next_heading)
            self.next_heading = None
        elif self.next_heading in (90, 270) and aligned_x:
            self.setheading(self.next_heading)
            self.next_heading = None

    def move(self)-> None:
        "Move the player"
        if self.state != "stop":
            self.try_turn()
            self.forward(self.move_speed)
            self._apply_screen_wraparound()

    def _apply_screen_wraparound(self)-> None:
        if round(self.ycor()) > SCREEN_HEIGHT / 2 - SCORE_ROWS * CELL_SIZE:
            self.sety(-SCREEN_HEIGHT / 2)
        elif round(self.ycor()) < -SCREEN_HEIGHT / 2:
            self.sety(SCREEN_HEIGHT / 2 - SCORE_ROWS * CELL_SIZE)
        elif round(self.xcor()) < -SCREEN_WIDTH / 2:
            self.setx(SCREEN_WIDTH / 2)
        elif round(self.xcor()) > SCREEN_WIDTH / 2:
            self.setx(-SCREEN_WIDTH / 2)

    def check_wall_collision(self)-> None:
        "Check if the player is colliding with a wall"
        rounded_x: int = round(self.xcor())
        rounded_y: int = round(self.ycor())
        heading: int = self.get_heading()
        half_cell: float = CELL_SIZE / 2

        for x, y in self.walls:
            dx = rounded_x - x
            dy = rounded_y - y

            if abs(dx) > CELL_SIZE or abs(dy) > CELL_SIZE:
                continue

            if heading == 0:
                if -half_cell < dx + half_cell < half_cell and -half_cell <= dy <= half_cell:
                    self.setx(x - CELL_SIZE)
                    break
                if -half_cell < dx + half_cell < half_cell and half_cell < dy < CELL_SIZE:
                    self.sety(y + CELL_SIZE)
                elif -half_cell < dx + half_cell < half_cell and -CELL_SIZE < dy < -half_cell:
                    self.sety(y - CELL_SIZE)

            elif heading == 180:
                if -half_cell < dx - half_cell < half_cell and -half_cell <= dy <= half_cell:
                    self.setx(x + CELL_SIZE)
                    break
                if -half_cell < dx - half_cell < half_cell and half_cell < dy < CELL_SIZE:
                    self.sety(y + CELL_SIZE)
                elif -half_cell < dx - half_cell < half_cell and -CELL_SIZE < dy < -half_cell:
                    self.sety(y - CELL_SIZE)

            elif heading == 90:
                if -half_cell <= dx <= half_cell and -half_cell < dy + half_cell < half_cell:
                    self.sety(y - CELL_SIZE)
                    break
                if -half_cell < dy + half_cell < half_cell and half_cell < dx < CELL_SIZE:
                    self.setx(x + CELL_SIZE)
                elif -half_cell < dy + half_cell < half_cell and -CELL_SIZE < dx < -half_cell:
                    self.setx(x - CELL_SIZE)

            elif heading == 270:
                if -half_cell <= dx <= half_cell and -half_cell < dy - half_cell < half_cell:
                    self.sety(y + CELL_SIZE)
                    break
                if -half_cell < dy - half_cell < half_cell and half_cell < dx < CELL_SIZE:
                    self.setx(x + CELL_SIZE)
                elif -half_cell < dy - half_cell < half_cell and -CELL_SIZE < dx < -half_cell:
                    self.setx(x - CELL_SIZE)

        self._snap_to_grid()

    def turn_right(self)-> None:
        "Turn the player right"
        self.queue_direction(0)

    def turn_left(self)-> None:
        "Turn the player left"
        self.queue_direction(180)

    def turn_up(self)-> None:
        "Turn the player up"
        self.queue_direction(90)

    def turn_down(self)-> None:
        "Turn the player down"
        self.queue_direction(270)

    def boost_speed(self)-> None:
        "Increase the player's speed after eating a power pellet"
        self.move_speed = POWER_PELLET_SPEED

    def reset_speed(self)-> None:
        "Reset the player's speed to the default speed"
        self.move_speed = self.default_move_speed


class Enemy(Actor):
    "Enemy class"

    def __init__(
        self,
        start_x: float,
        start_y: float,
        walls: list[Coordinate],
        player: "Player",
    ) -> None:
        super().__init__()
        self.showturtle()
        self.shape("circle")
        self.shapesize(1.4)
        self.pencolor("white")
        self.fillcolor("red")
        self.goto(start_x, start_y)
        self.state = "stop"
        self.walls = walls
        self.player = player
        self.setheading(random.choice([0, 90, 180, 270]))

    def start_move(self)-> None:
        "Start enemy movement after the game intro delay"
        self.state = "move"

    def move(self)-> None:
        "Move the enemy"
        if self.state != "stop":
            self.forward(ENEMY_MOVE_SPEED)
            self._apply_screen_wraparound()

    def _apply_screen_wraparound(self)-> None:
        if round(self.ycor()) > SCREEN_HEIGHT / 2 - SCORE_ROWS * CELL_SIZE:
            self.sety(-SCREEN_HEIGHT / 2)
        elif round(self.ycor()) < -SCREEN_HEIGHT / 2:
            self.sety(SCREEN_HEIGHT / 2 - SCORE_ROWS * CELL_SIZE)
        elif round(self.xcor()) < -SCREEN_WIDTH / 2:
            self.setx(SCREEN_WIDTH / 2)
        elif round(self.xcor()) > SCREEN_WIDTH / 2:
            self.setx(-SCREEN_WIDTH / 2)

    def check_wall_collision(self)-> None:
        "Check if the enemy is colliding with a wall"
        rounded_x: int = round(self.xcor())
        rounded_y: int = round(self.ycor())
        heading: int = self.get_heading()
        half_cell: float = CELL_SIZE / 2

        for x, y in self.walls:
            dx = rounded_x - x
            dy = rounded_y - y

            if abs(dx) > CELL_SIZE or abs(dy) > CELL_SIZE:
                continue

            if heading == 0 and -half_cell < dx + half_cell < half_cell and -half_cell <= dy <= half_cell:
                self.setx(x - CELL_SIZE)
                self.choose_new_direction()
                break
            elif heading == 180 and -half_cell < dx - half_cell < half_cell and -half_cell <= dy <= half_cell:
                self.setx(x + CELL_SIZE)
                self.choose_new_direction()
                break
            elif heading == 90 and -half_cell <= dx <= half_cell and -half_cell < dy + half_cell < half_cell:
                self.sety(y - CELL_SIZE)
                self.choose_new_direction()
                break
            elif heading == 270 and -half_cell <= dx <= half_cell and -half_cell < dy - half_cell < half_cell:
                self.sety(y + CELL_SIZE)
                self.choose_new_direction()
                break

        self._snap_to_grid()

    def choose_new_direction(self)-> None:
        "Pick a new direction that does not lead into a wall"
        current_x = self.xcor()
        current_y = self.ycor()
        options = [
            (current_x + CELL_SIZE, current_y, 0),
            (current_x - CELL_SIZE, current_y, 180),
            (current_x, current_y + CELL_SIZE, 90),
            (current_x, current_y - CELL_SIZE, 270),
        ]
        valid_options = [
            (x, y, heading)
            for x, y, heading in options
            if not self._cell_is_wall(x, y, self.walls)
        ]

        if valid_options:
            _, _, heading = random.choice(valid_options)
            self.setheading(heading)

        self.state = "move"

    def go_after_player(self)-> None:
        "Turn toward the player when they are within radar range"
        if self.state == "stop" or self.distance(self.player) > ENEMY_RADAR:
            return

        player_x = round(self.player.xcor())
        player_y = round(self.player.ycor())
        enemy_x = round(self.xcor())
        enemy_y = round(self.ycor())
        heading = self.get_heading()

        if heading in (0, 180):
            if player_x + CELL_SIZE / 2 > enemy_x > player_x - CELL_SIZE / 2:
                if player_y > enemy_y:
                    self.setheading(90)
                elif player_y < enemy_y:
                    self.setheading(270)
        elif heading in (90, 270):
            if player_y + CELL_SIZE / 2 > enemy_y > player_y - CELL_SIZE / 2:
                if player_x > enemy_x:
                    self.setheading(0)
                elif player_x < enemy_x:
                    self.setheading(180)

        if enemy_y == player_y:
            if player_x > enemy_x:
                self.setheading(0)
            elif player_x < enemy_x:
                self.setheading(180)
        elif enemy_x == player_x:
            if player_y > enemy_y:
                self.setheading(90)
            elif player_y < enemy_y:
                self.setheading(270)
