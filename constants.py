"""
this file contains all constant global variables.
constants are variables that don't change their values.
constant variables are noted with upper case letters
"""

# grid size
CELL_SIZE = 30
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 850
GRID_WIDTH = SCREEN_WIDTH // CELL_SIZE
GRID_ROWS = SCREEN_HEIGHT // CELL_SIZE
GRID_COLUMNS = GRID_WIDTH
ROW_MARGIN = (SCREEN_WIDTH - (CELL_SIZE * GRID_COLUMNS)) / 2
COLUMN_MARGIN = (SCREEN_HEIGHT - (CELL_SIZE * GRID_ROWS)) / 2

# our full screen grid is 28 rows x 33 columns, this leaves a
# margin of 5 on each side of the horizontal and vertical axis
# the top 2 rows will be used to display score and other game data
SCORE_ROWS = 2
MAZE_GRID_ROWS = GRID_ROWS - SCORE_ROWS
MAZE_GRID_COLUMNS = GRID_COLUMNS

# We need to calculate the start position for the maze level considering
# to exclude the top 2 rows; we start from the top left coordinate
# and finish at the bottom right coordinate
MAZE_LEVEL_START_X = (-SCREEN_WIDTH / 2) + ROW_MARGIN + (CELL_SIZE / 2)
MAZE_LEVEL_START_Y = (
    (SCREEN_HEIGHT / 2) - COLUMN_MARGIN - (SCORE_ROWS * CELL_SIZE) - (CELL_SIZE / 2)
)

# Pac-Man parameters
# speeds must divide evenly into CELL_SIZE (30) to stay smooth on the grid
PLAYER_MOVE_SPEED = 10

ENEMY_NUMBER = 7

# Enemy parameters
ENEMY_MOVE_SPEED = 10
POWER_PELLET_SPEED = 15
POWER_PELLET_DURATION_MS = 3000
ENEMY_RADAR = CELL_SIZE * 5
GAME_START_DELAY_MS = 2500

# game loop
GAME_FPS = 120
