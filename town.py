"""Draws the town as a 3D board. It only draws, so nothing here changes the game."""

from dataclasses import dataclass

import pygame

import config

# Draw this many times too big, then shrink the picture to get smooth edges.
SMOOTHING = 2


@dataclass
class View:
    """The picture we're drawing the town on, and how big a tile is on it."""

    picture: pygame.Surface
    tile_width: float


def ring_tiles(ring):
    """Return the (column, row) of each tile in one ring, nearest the middle first.

    Ring 0 is the whole starting board. Each later ring goes around the ones
    before it, so its tiles can have negative columns and rows.
    """
    columns, rows = config.TOWN_COLUMNS, config.TOWN_ROWS
    tiles = [
        (column, row)
        for column in range(-ring, columns + ring)
        for row in range(-ring, rows + ring)
        if ring == 0
        or column in (-ring, columns + ring - 1)
        or row in (-ring, rows + ring - 1)
    ]
    middle_column, middle_row = (columns - 1) / 2, (rows - 1) / 2
    return sorted(tiles, key=lambda t: abs(t[0] - middle_column) + abs(t[1] - middle_row))


def all_tiles(rings):
    """Return every tile once the board has grown by this many rings.

    New tiles go at the end, so a building's place in the list never changes.
    """
    return [tile for ring in range(rings + 1) for tile in ring_tiles(ring)]


def tile_width(zoom):
    """Return how wide a tile is, so that a board with `zoom` extra rings just fits.

    `zoom` can be part way between two sizes, like 0.5, while the view moves.
    """
    tiles_across = (config.TOWN_COLUMNS + config.TOWN_ROWS) / 2 + 2 * zoom
    return config.LAND_WIDTH / tiles_across


def to_screen(view, x, y, height=0):
    """Turn a place in the town into a place in the picture.

    `x` counts tiles down and to the right, `y` down and to the left, and
    `height` straight up. The middle of the town always stays in the same spot.
    """
    x -= config.TOWN_COLUMNS / 2
    y -= config.TOWN_ROWS / 2
    tile_height = view.tile_width * config.TILE_HEIGHT
    left, top = config.TOWN_CENTER
    left += (x - y) * view.tile_width / 2
    top += (x + y) * tile_height / 2 - height * tile_height
    return left * SMOOTHING, top * SMOOTHING


def shade(color, light):
    """Return the color made darker. 1 is the full color and 0 is black."""
    return tuple(int(part * light) for part in color)


def draw_flat(view, color, corners, height):
    """Draw a flat shape lying at `height` above the ground."""
    pygame.draw.polygon(view.picture, color, [to_screen(view, x, y, height) for x, y in corners])


def draw_wall(view, color, start, end, bottom, top):
    """Draw a wall standing between two corners."""
    points = [
        to_screen(view, *start, bottom), to_screen(view, *end, bottom),
        to_screen(view, *end, top), to_screen(view, *start, top),
    ]
    pygame.draw.polygon(view.picture, color, points)


def draw_block(view, column, row, block):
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
    draw_wall(view, shade(color, 0.8), left, front, bottom, top)
    draw_wall(view, shade(color, 0.6), front, right, bottom, top)
    draw_flat(view, block.get("roof", color), [back, right, front, left], top)

    if "roof" in block:
        peak = to_screen(view, x, y, top + block["roof_height"])
        for corner, light in [(left, 1), (right, 0.75)]:
            points = [to_screen(view, *corner, top), to_screen(view, *front, top), peak]
            pygame.draw.polygon(view.picture, shade(block["roof"], light), points)


def draw_tile(view, column, row, building, has_tree):
    """Draw a tile's ground and whatever stands on it."""
    ground = config.GRASS_COLORS[(column + row) % 2]
    blocks = config.TREE_BLOCKS if has_tree else []
    if building:
        ground = config.BUILDING_SHAPES[building]["ground"]
        blocks = config.BUILDING_SHAPES[building]["blocks"]

    corners = [(column, row), (column + 1, row), (column + 1, row + 1), (column, row + 1)]
    draw_flat(view, ground, corners, 0)
    for block in blocks:
        draw_block(view, column, row, block)


def draw_fading_tile(view, column, row, building, has_tree, faded):
    """Draw a tile part way between its building (0) and bare land (1)."""
    draw_tile(view, column, row, None, has_tree)
    with_building = View(view.picture.copy(), view.tile_width)
    draw_tile(with_building, column, row, building, has_tree)
    with_building.picture.set_alpha(int(255 * (1 - faded)))
    view.picture.blit(with_building.picture, (0, 0))


def draw_town(screen, plots, rings, zoom, fading=None):
    """Draw the whole town. `plots` lists what is on each tile, from the middle out.

    `rings` is how many times the board has grown. `zoom` follows it more slowly,
    which is what makes the view glide outwards.
    `fading` is a plot that is fading away and how faded it is, or None.
    """
    width, height = config.TOWN_SIZE
    picture = pygame.Surface((width * SMOOTHING, height * SMOOTHING))
    picture.fill(config.BACKGROUND_COLOR)
    view = View(picture, tile_width(zoom))

    # The soil you can see along the two front edges.
    last_column, last_row = config.TOWN_COLUMNS + rings, config.TOWN_ROWS + rings
    left, right, front = (-rings, last_row), (last_column, -rings), (last_column, last_row)
    thickness = config.LAND_THICKNESS
    draw_wall(view, shade(config.SOIL_COLOR, 0.8), left, front, -thickness, 0)
    draw_wall(view, shade(config.SOIL_COLOR, 0.6), front, right, -thickness, 0)

    # Draw the back tiles first, so the ones in front cover them.
    tiles = list(enumerate(all_tiles(rings)))
    tiles.sort(key=lambda tile: sum(tile[1]))
    for index, (column, row) in tiles:
        has_tree = index % config.TREE_EVERY == 0
        if fading and index == fading[0]:
            draw_fading_tile(view, column, row, plots[index], has_tree, fading[1])
        else:
            draw_tile(view, column, row, plots[index], has_tree)

    screen.blit(pygame.transform.smoothscale(picture, config.TOWN_SIZE), config.TOWN_POSITION)
