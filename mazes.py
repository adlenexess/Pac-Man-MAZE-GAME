"""
this file contains the different maze levels
and functions that calculates, store and returns the coordinates for the walls and the pellets.
X = Wall
. = pellet
O = power pellet
  = empty (no pellet inside enclosed walls)
"""

from collections import deque

from constants import (CELL_SIZE, MAZE_GRID_ROWS, MAZE_GRID_COLUMNS, MAZE_LEVEL_START_X, MAZE_LEVEL_START_Y)

VALID_MAZE_CHARACTERS = frozenset("X.O ")

#maze level must have ROWS = GRID_ROWS - 2 (2 is to leave space for scoring and text)
#maze level must have COLUMNS = GRID_COLUMNS
maze_level_1_raw: list[str] = [
    "XXXXXXXXXXXXXXXX.XXXXXXXXXXXXXXXX",
    "X..............................OX",
    "X.XXX.XXX.XXXXXX.XXXXXX.XXX.XXX.X",
    "X.X X.X X.X    X.X    X.X X.X X.X",
    "X.XXX.X X.XXXXXX.XXXXXX.X X.XXX.X",
    "X.....XXX.X....X.X....X.XXX.....X",
    "XXXXX.......XX.X.X.XX.......XXXXX",
    "X.....XXXXX...........XXXXX.....X",
    "X.XXX.......XXXXXXXXX.......XXX.X",
    "X.....XXXXX...........XXXXX.....X",
    "X.XXX...O...XXXX.XXXX.......XXX.X",
    "X.X X.XXXXX.X  X.X  X.XXXXX.X X.X",
    "X.X X.X   X.X  X.X  X.X   X.X X.X",
    "X.X X.X   X.X  X.X  X.X   X.X X.X",
    "X.X X.XXXXX.X  X.X  X.XXXXX.X X.X",
    "X.XXX.......XXXX.XXXX...O...XXX.X",
    "X.....XXXXX...........XXXXX.....X",
    "X.XXX.......XXXXXXXXX.......XXX.X",
    "X.....XXXXX...........XXXXX.....X",
    "XXXXX.......XX.X.X.XX.......XXXXX",
    "X.....XXX.X....X.X....X.XXX.....X",
    "X.XXX.X X.XXXXXX.XXXXXX.X X.XXX.X",
    "X.X X.X X.X    X.X    X.X X.X X.X",
    "X.XXX.XXX.XXXXXX.XXXXXX.XXX.XXX.X",
    "XO..............................X",
    "XXXXXXXXXXXXXXXX.XXXXXXXXXXXXXXXX",
]

Coordinate = tuple[float, float]


def _validate_maze_level(maze_level: list[str]) -> None:
    "Check that the maze level matches the expected grid size and characters."
    if len(maze_level) != MAZE_GRID_ROWS:
        raise ValueError(
            f"Maze must have {MAZE_GRID_ROWS} rows, got {len(maze_level)}"
        )

    for row_index, row in enumerate(maze_level):
        if len(row) != MAZE_GRID_COLUMNS:
            raise ValueError(
                f"Row {row_index} must have {MAZE_GRID_COLUMNS} columns, got {len(row)}"
            )

        invalid_characters = set(row) - VALID_MAZE_CHARACTERS
        if invalid_characters:
            raise ValueError(
                f"Row {row_index} has invalid characters: {sorted(invalid_characters)}"
            )


def _clear_enclosed_pellets(maze_level: list[str]) -> list[str]:
    """Replace pellets trapped inside wall enclosures with empty space."""
    rows = len(maze_level)
    columns = len(maze_level[0])
    reachable: set[tuple[int, int]] = set()
    queue: deque[tuple[int, int]] = deque()

    for row in range(rows):
        for column in range(columns):
            if maze_level[row][column] in ".O" and (
                row in (0, rows - 1) or column in (0, columns - 1)
            ):
                queue.append((row, column))

    while queue:
        row, column = queue.popleft()
        if (row, column) in reachable:
            continue
        if maze_level[row][column] not in ".O":
            continue
        reachable.add((row, column))
        for d_row, d_column in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            next_row = row + d_row
            next_column = column + d_column
            if 0 <= next_row < rows and 0 <= next_column < columns:
                queue.append((next_row, next_column))

    cleaned_maze: list[str] = []
    for row in range(rows):
        row_chars: list[str] = []
        for column in range(columns):
            character = maze_level[row][column]
            if character in ".O" and (row, column) not in reachable:
                row_chars.append(" ")
            else:
                row_chars.append(character)
        cleaned_maze.append("".join(row_chars))

    return cleaned_maze


_validate_maze_level(maze_level_1_raw)
maze_level_1 = _clear_enclosed_pellets(maze_level_1_raw)


def calculate_maze_data(maze_level: list[str]) -> tuple[list[Coordinate], list[Coordinate], list[Coordinate]]:
    "Setup maze level"
    _validate_maze_level(maze_level)

    walls: list[Coordinate] = []
    pellets: list[Coordinate] = []
    power_pellets: list[Coordinate] = []
    #iterate over each row of the maze level
    for row in range(len(maze_level)):
        #iterate over each column of the maze level
        for column in range(len(maze_level[row])):
            #store the coordinates of the character[row][column]
            character = maze_level[row][column]
            #row count start from 0 to 25 (26 not included)
            #column count start from 0 to 32 (33 not included)
            #the following x,y formulas consider position when starting to from 0
            character_x: float = MAZE_LEVEL_START_X + CELL_SIZE * column
            character_y: float = MAZE_LEVEL_START_Y - CELL_SIZE * row
            #if character = "X" (wall), append the coordinates of that wall to the walls list
            if character == "X":
                walls.append((character_x, character_y))
            #if character = "." (pellet), append the coordinates of that pellet to the pellets list
            elif character == ".":
                pellets.append((character_x, character_y))
            #if character = "O" (power pellet), append the coordinates of that power pellet to the power pellets list
            elif character == "O":
                power_pellets.append((character_x, character_y))
    #return the walls, pellets and power pellets lists
    return walls, pellets, power_pellets
