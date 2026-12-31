"""Draws the town as a 3D board. It only draws, so nothing here changes the game."""

import pygame

import config

# Draw this many times too big, then shrink the picture to get smooth edges.
SMOOTHING = 2


def tile_order():
    """Return the (column, row) of every tile, starting from the middle of the town."""
    middle_column = (config.TOWN_COLUMNS - 1) / 2
    middle_row = (config.TOWN_ROWS - 1) / 2
    tiles = [(c, r) for c in range(config.TOWN_COLUMNS) for r in range(config.TOWN_ROWS)]
    return sorted(tiles, key=lambda t: abs(t[0] - middle_column) + abs(t[1] - middle_row))


def to_screen(x, y, height=0):
    """Turn a place in the town into a place in the picture.

    `x` counts tiles down and to the right, `y` down and to the left, and
    `height` straight up.
    """
    left, top = config.TOWN_TOP_CORNER
    left += (x - y) * config.TILE_WIDTH / 2
    top += (x + y) * config.TILE_HEIGHT / 2 - height * config.TILE_HEIGHT
    return left * SMOOTHING, top * SMOOTHING


def shade(color, light):
    """Return the color made darker. 1 is the full color and 0 is black."""
    return tuple(int(part * light) for part in color)


def draw_flat(picture, color, corners, height):
    """Draw a flat shape lying at `height` above the ground."""
    pygame.draw.polygon(picture, color, [to_screen(x, y, height) for x, y in corners])


def draw_wall(picture, color, start, end, bottom, top):
    """Draw a wall standing between two corners."""
    points = [
        to_screen(*start, bottom), to_screen(*end, bottom),
        to_screen(*end, top), to_screen(*start, top),
    ]
    pygame.draw.polygon(picture, color, points)


def draw_block(picture, column, row, block):
    """Draw one block, with a pointed roof if it has one.

    Only two walls ever face us. Making each one a different brightness is what
    makes the block look solid.
    """
    x, y = column + block["at"][0], row + block["at"][1]
    half_x, half_y = block["size"][0] / 2, block["size"][1] / 2
    back = (x - half_x, y - half_y)
    right = (x + half_x, y - half_y)
    front = (x + half_x, y + half_y)
    left = (x - half_x, y + half_y)

    color = block["color"]
    bottom = block.get("base", 0)
    top = bottom + block.get("height", 0)
    draw_wall(picture, shade(color, 0.8), left, front, bottom, top)
    draw_wall(picture, shade(color, 0.6), front, right, bottom, top)
    draw_flat(picture, block.get("roof", color), [back, right, front, left], top)

    if "roof" in block:
        peak = to_screen(x, y, top + block["roof_height"])
        for corner, light in [(left, 1), (right, 0.75)]:
            points = [to_screen(*corner, top), to_screen(*front, top), peak]
            pygame.draw.polygon(picture, shade(block["roof"], light), points)


def draw_tile(picture, column, row, building, has_tree):
    """Draw a tile's ground and whatever stands on it."""
    ground = config.GRASS_COLORS[(column + row) % 2]
    blocks = config.TREE_BLOCKS if has_tree else []
    if building:
        ground = config.BUILDING_SHAPES[building]["ground"]
        blocks = config.BUILDING_SHAPES[building]["blocks"]

    corners = [(column, row), (column + 1, row), (column + 1, row + 1), (column, row + 1)]
    draw_flat(picture, ground, corners, 0)
    for block in blocks:
        draw_block(picture, column, row, block)


def draw_fading_tile(picture, column, row, building, has_tree, faded):
    """Draw a tile part way between its building (0) and bare land (1)."""
    draw_tile(picture, column, row, None, has_tree)
    with_building = picture.copy()
    draw_tile(with_building, column, row, building, has_tree)
    with_building.set_alpha(int(255 * (1 - faded)))
    picture.blit(with_building, (0, 0))


def draw_town(screen, plots, fading=None):
    """Draw the whole town. `plots` lists what is on each tile, from the middle out.

    `fading` is a plot that is fading away and how faded it is, or None.
    """
    width, height = config.TOWN_SIZE
    picture = pygame.Surface((width * SMOOTHING, height * SMOOTHING))
    picture.fill(config.BACKGROUND_COLOR)

    # The soil you can see along the two front edges.
    left, right = (0, config.TOWN_ROWS), (config.TOWN_COLUMNS, 0)
    front = (config.TOWN_COLUMNS, config.TOWN_ROWS)
    thickness = config.LAND_THICKNESS
    draw_wall(picture, shade(config.SOIL_COLOR, 0.8), left, front, -thickness, 0)
    draw_wall(picture, shade(config.SOIL_COLOR, 0.6), front, right, -thickness, 0)

    # Draw the back tiles first, so the ones in front cover them.
    tiles = list(enumerate(tile_order()))
    tiles.sort(key=lambda tile: sum(tile[1]))
    for index, (column, row) in tiles:
        has_tree = index % config.TREE_EVERY == 0
        if fading and index == fading[0]:
            draw_fading_tile(picture, column, row, plots[index], has_tree, fading[1])
        else:
            draw_tile(picture, column, row, plots[index], has_tree)

    screen.blit(pygame.transform.smoothscale(picture, config.TOWN_SIZE), config.TOWN_POSITION)
