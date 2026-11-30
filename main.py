"""
 main.py is the main game file for the project.
 it is the first starting point of the game.
 it puts everything together - the screen, the player, the enemies, the score, the game over screen, etc.
 """

import math
import turtle
import random
from turtle import Screen
from constants import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    GAME_FPS,
    CELL_SIZE,
    ENEMY_NUMBER,
    POWER_PELLET_DURATION_MS,
    ENEMY_RADAR,
    GAME_START_DELAY_MS,
)
from renderer import Wall, Pellet, PowerPellet, UiPen
from actors import Player, Enemy
from ai import PacmanAI


class GameModeMenu:
    """Clickable start menu for choosing manual or autonomous play."""

    def __init__(self, screen: Screen) -> None:
        self.screen = screen
        self.pen = turtle.Turtle(visible=False)
        self.pen.speed(0)
        self.pen.penup()
        self.pen.color("white")
        self._on_select = None
        self._finished = False

    def _rectangle(self, left: float, bottom: float, right: float, top: float,
                   fill: str, outline: str = "white") -> None:
        self.pen.goto(left, bottom)
        self.pen.color(outline, fill)
        self.pen.pendown()
        self.pen.begin_fill()
        for x, y in ((right, bottom), (right, top), (left, top), (left, bottom)):
            self.pen.goto(x, y)
        self.pen.end_fill()
        self.pen.penup()

    def show(self, on_select) -> None:
        """Draw the menu and wait for a click on one of the two choices."""
        self._on_select = on_select
        self.pen.clear()
        self._rectangle(-260, -155, 260, 155, "#10182b", "deepskyblue")
        self.pen.color("yellow")
        self.pen.goto(0, 95)
        self.pen.write("PAC-MAN", align="center", font=("Arial", 30, "bold"))
        self.pen.color("white")
        self.pen.goto(0, 55)
        self.pen.write("Choose how you want to play", align="center",
                       font=("Arial", 15, "normal"))

        self._rectangle(-205, -5, 205, 45, "#145a32", "lime")
        self.pen.color("white")
        self.pen.goto(0, 7)
        self.pen.write("AI AGENT  -  Play automatically", align="center",
                       font=("Arial", 14, "bold"))

        self._rectangle(-205, -75, 205, -25, "#174a7e", "deepskyblue")
        self.pen.color("white")
        self.pen.goto(0, -60)
        self.pen.write("MANUAL  -  Use arrow keys", align="center",
                       font=("Arial", 14, "bold"))

        self.pen.color("silver")
        self.pen.goto(0, -112)
        self.pen.write("Click an option to start", align="center",
                       font=("Arial", 11, "normal"))
        self.screen.onclick(self._handle_click)
        self.screen.update()

    def _handle_click(self, x: float, y: float) -> None:
        if self._finished:
            return
        if -205 <= x <= 205 and -5 <= y <= 45:
            self._select("ai")
        elif -205 <= x <= 205 and -75 <= y <= -25:
            self._select("manual")

    def _select(self, mode: str) -> None:
        self._finished = True
        self.screen.onclick(None)
        self.pen.clear()
        if self._on_select is not None:
            self._on_select(mode)


# set up the screen

def init_screen() -> Screen:
    "Initialize main screen, and return it when called"
    #create the game screen and store it in a variable screen
    screen: Screen = turtle.Screen()
    #Disable automatic screen updates to improve performance
    screen.tracer(0)
    #Set the screen title
    screen.title("PAC-MAN | @Adlene")
    #set screen size
    screen.setup(width=SCREEN_WIDTH, height=SCREEN_HEIGHT)
    #set background color
    screen.bgcolor("black")
    #return the screen
    return screen

def bind_controls(screen: Screen, player: Player, ai: PacmanAI | None = None) -> None:
    "Bind keyboard controls; an arrow-key press hands control to the player."
    screen.listen()

    def manual_turn(turn) -> None:
        if ai is not None:
            ai.disable()
        turn()

    screen.onkeypress(lambda: manual_turn(player.turn_right), "Right")
    screen.onkeypress(lambda: manual_turn(player.turn_left), "Left")
    screen.onkeypress(lambda: manual_turn(player.turn_up), "Up")
    screen.onkeypress(lambda: manual_turn(player.turn_down), "Down")

def game_loop(
    screen: Screen,
    player: Player,
    score_pen: UiPen,
    lives_pen: UiPen,
    pellet_pen: Pellet,
    power_pellet_pen: PowerPellet,
    player_start_x: float,
    player_start_y: float,
    enemies: list[Enemy],
    ai: PacmanAI | None = None,
) -> None:
    """
    real time updates
    this is the game engine.
    keeps everything moving, updating and reacting in real time.
    Main game loop, handles the game logic and the game loop
    """
    pellet_stamps = pellet_pen.stamps
    power_stamps = power_pellet_pen.stamps
    frame_reward = -0.01  # small step cost encourages efficient routes

    score_pen.write_score(player.score, player.lives, pellet_stamps, power_stamps)
    lives_pen.write_lives(player.lives, pellet_stamps, power_stamps)

    #pellets check
    for (px, py), stamp_id in list(pellet_pen.stamps.items()):
        if player.distance(px, py) < CELL_SIZE / 2:
            if (px, py) != (player_start_x, player_start_y):
                player.score += 2
                frame_reward += 10.0
            pellet_pen.clearstamp(stamp_id)
            del pellet_pen.stamps[(px, py)]

    #power pellets check
    for (px, py), stamp_id in list(power_pellet_pen.stamps.items()):
        if player.distance(px, py) < CELL_SIZE / 2:
            power_pellet_pen.clearstamp(stamp_id)
            del power_pellet_pen.stamps[(px, py)]
            player.score += 5
            frame_reward += 20.0
            player.boost_speed()
            screen.ontimer(player.reset_speed, POWER_PELLET_DURATION_MS)

    # Let the Q-learning agent observe the current game state and choose an action.
    if ai is not None:
        ai.update(
            set(pellet_pen.stamps),
            set(power_pellet_pen.stamps),
            enemies,
            reward=frame_reward,
        )

    #update the screen
    player.move()
    player.check_wall_collision()

    #update the enemies
    for enemy in enemies:
        enemy.move()
        enemy.check_wall_collision()
        enemy.go_after_player()

        #collision player and enemy
        if enemy.distance(player) < CELL_SIZE / 2:
            remaining_pellets = list(pellet_pen.stamps.keys())
            safe_spots = [
                coord
                for coord in remaining_pellets
                if all(
                    other_enemy.distance(coord) > ENEMY_RADAR
                    for other_enemy in enemies
                )
            ]
            if safe_spots:
                respawn_x, respawn_y = random.choice(safe_spots)
            else:
                respawn_x, respawn_y = player_start_x, player_start_y
            player.goto(respawn_x, respawn_y)
            player.state = "stop"
            player.lives -= 1
            if ai is not None and ai.enabled:
                ai.pending_reward -= 100.0
                ai._learn(None, ai.pending_reward, terminal=True)
                ai._last_decision_node = None

    game_won = (
        len(pellet_pen.stamps) == 0 and len(power_pellet_pen.stamps) == 0
    )
    game_over = player.lives <= 0

    score_pen.write_score(
        player.score, player.lives, pellet_pen.stamps, power_pellet_pen.stamps
    )
    lives_pen.write_lives(
        player.lives, pellet_pen.stamps, power_pellet_pen.stamps
    )

    if game_won or game_over:
        if ai is not None and ai.enabled:
            ai.finish_episode(100.0 if game_won else -100.0)
        player.state = "stop"
        if game_over:
            player.hideturtle()
        for other_enemy in enemies:
            other_enemy.state = "stop"
        screen.update()
        screen.ontimer(screen.bye, 3000)
        return

    screen.update()
    screen.ontimer(
        lambda: game_loop(
            screen,
            player,
            score_pen,
            lives_pen,
            pellet_pen,
            power_pellet_pen,
            player_start_x,
            player_start_y,
            enemies,
            ai,
        ),
        1000 // GAME_FPS,
    )

def create_enemies(
    pellet_coords: list[tuple[float, float]],
    walls: list[tuple[float, float]],
    player_start: tuple[float, float],
    player: Player,
    count: int,
) -> list[Enemy]:
    "Create enemies on pellets far from the player's start position"
    enemies: list[Enemy] = []
    used_positions = {player_start}

    safe_spots = [
        coord
        for coord in pellet_coords
        if coord not in used_positions
        and math.dist(coord, player_start) > ENEMY_RADAR
    ]

    if not safe_spots:
        safe_spots = [
            coord for coord in pellet_coords if coord not in used_positions
        ]

    for _ in range(count):
        if not safe_spots:
            break
        enemy_start_coor = random.choice(safe_spots)
        safe_spots.remove(enemy_start_coor)
        used_positions.add(enemy_start_coor)
        enemies.append(
            Enemy(enemy_start_coor[0], enemy_start_coor[1], walls, player)
        )

    return enemies

def start_game(
    screen: Screen,
    player: Player,
    enemies: list[Enemy],
    ai: PacmanAI | None,
    mode: str,
) -> None:
    """Start the selected mode and release the enemies."""
    bind_controls(screen, player, ai)
    if ai is not None:
        ai.enabled = mode == "ai"
    for enemy in enemies:
        enemy.start_move()

def main() -> None:
    """
    Main function, the entry point of the game.
    Initializes the screen and starts the game loop.
    """
    #call the init_screen function to create the screen
    screen = init_screen()

    #creating rendering instances
    wall = Wall()
    pellet = Pellet()
    power_pellet = PowerPellet()
    ui_pen = UiPen()
    score_pen = UiPen()
    lives_pen = UiPen()

    #calling the instance functions
    wall.draw()
    walls = wall.walls
    pellet.draw()
    power_pellet.draw()
    ui_pen.draw_ui_area()

    #player start position(on random pellet)
    player_start_coor: tuple[float, float] = random.choice(pellet.pellets)
    player_start_x: float = player_start_coor[0]
    player_start_y: float = player_start_coor[1]

    #create the player instance
    player: Player = Player(walls)
    player.goto(player_start_x, player_start_y)

    #create the enemy instances
    enemies = create_enemies(
        pellet.pellets,
        walls,
        player_start_coor,
        player,
        ENEMY_NUMBER,
    )

    # Create the smart AI. The player chooses AI or manual play in the menu.
    ai = PacmanAI(player, walls)
    mode_menu = GameModeMenu(screen)

    def begin_selected_mode(mode: str) -> None:
        # Keep the original intro delay before the selected mode begins.
        screen.ontimer(
            lambda: start_game(screen, player, enemies, ai, mode),
            GAME_START_DELAY_MS,
        )

    mode_menu.show(begin_selected_mode)

    # The game loop runs behind the menu, but actors remain stopped until a
    # mode is selected and the intro delay has elapsed.
    #call the game_loop function to start the game loop
    game_loop(
        screen,
        player,
        score_pen,
        lives_pen,
        pellet,
        power_pellet,
        player_start_x,
        player_start_y,
        enemies,
        ai,
    )
    #keeps the main screen open
    screen.mainloop()

#this makes sure the game only starts when we run this file directly
#not if it's imported as a module in another file
if __name__ == "__main__":
    main()
