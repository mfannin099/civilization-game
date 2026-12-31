"""Every number and table you can change to rebalance the game.

When you change something here, update rules.md to match.
"""

TOTAL_TURNS = 15
MOST_EXTRA_TURNS = 3  # without a limit, a rich town could play forever
STARTING_FOOD = 2
FOOD_PER_TURN = 1
BUILDINGS_PER_EXTRA_FOOD = 5  # every 5 buildings need 1 more food each turn
YEARS_LOST_PER_UNPAID_FOOD = 1
FOOD_PER_EXTRA_YEAR = 5
BEST_SCORE_FILE = "best_score.txt"  # delete this file to reset your best score
RESOURCES = ["food", "wood", "stone", "gold", "science"]

DICE_PER_ROLL = 2
DIE_FACES = [1, 2, 3, 4, 5, 6]

# The dice total decides which resource you get.
RESOURCES_PER_ROLL = 3
RESOURCE_FOR_TOTAL = {
    2: "any",
    3: "science",
    4: "gold",
    5: "stone",
    6: "wood",
    7: "food",
    8: "wood",
    9: "stone",
    10: "gold",
    11: "science",
    12: "any",
}

# Change or add a building here.
#   cost:     what you pay once
#   requires: buildings you must already own (you keep them)
#   per_turn: resources it gives you every turn
#   per_roll: how much it adds to what each roll pays
#   food_needed: extra food your people need every turn
#   years:    the fewest and most years it can last after the game
#   extra_turns: how many turns building it adds to the game
# Give a new building a shape too, in BUILDING_SHAPES near the end of this file.
BUILDINGS = {
    "farm": {
        "cost": {"wood": 2},
        "requires": {},
        "per_turn": {"food": 1},
        "per_roll": 0,
        "food_needed": 0,
        "years": (1, 2),
        "extra_turns": 0,
    },
    "house": {
        "cost": {"wood": 2, "stone": 1},
        "requires": {},
        "per_turn": {},
        "per_roll": 1,
        "food_needed": 1,
        "years": (2, 4),
        "extra_turns": 0,
    },
    "library": {
        "cost": {"stone": 4, "gold": 1},
        "requires": {},
        "per_turn": {"science": 1},
        "per_roll": 0,
        "food_needed": 0,
        "years": (3, 5),
        "extra_turns": 0,
    },
    "monument": {
        "cost": {"stone": 6, "gold": 4},
        "requires": {},
        "per_turn": {},
        "per_roll": 0,
        "food_needed": 0,
        "years": (8, 12),
        "extra_turns": 1,
    },
    "hall": {
        "cost": {"wood": 4, "gold": 1},
        "requires": {},
        "per_turn": {},
        "per_roll": 0,
        "food_needed": 0,
        "years": (5, 7),
        "extra_turns": 0,
    },
    "lumber mill": {
        "cost": {"stone": 4},
        "requires": {},
        "per_turn": {"wood": 1},
        "per_roll": 0,
        "food_needed": 0,
        "years": (1, 3),
        "extra_turns": 0,
    },
    "stone quarry": {
        "cost": {"wood": 3},
        "requires": {"farm": 2, "house": 3},
        "per_turn": {"stone": 2},
        "per_roll": 0,
        "food_needed": 0,
        "years": (2, 4),
        "extra_turns": 0,
    },
    "gold mine": {
        "cost": {"wood": 3, "stone": 2},
        "requires": {"farm": 4, "house": 6},
        "per_turn": {"gold": 2},
        "per_roll": 0,
        "food_needed": 0,
        "years": (2, 4),
        "extra_turns": 0,
    },
}

# All you can build on a turn when you couldn't pay all your food.
HUNGRY_CAN_BUILD = ["farm"]

# What you unlock at each science level. Science is never spent.
#   upgrades: building settings that replace the ones in BUILDINGS
#   blocks:   setbacks that can no longer hurt you
#   text:     what to tell the player, so keep it in step with the numbers
YEARS_PER_TIER = 1
SCIENCE_TIERS = {
    5: {
        "upgrades": {"farm": {"per_turn": {"food": 2}}},
        "blocks": [],
        "text": "Farms give +2 food each",
    },
    10: {
        "upgrades": {"house": {"per_roll": 2}},
        "blocks": [],
        "text": "Houses add +2 to each roll",
    },
    15: {
        "upgrades": {},
        "blocks": ["storm", "earthquake"],
        "text": "Storms and earthquakes can't hurt you",
    },
    20: {
        "upgrades": {"hall": {"years": (7, 9)}},
        "blocks": [],
        "text": "Halls last 7 to 9 years",
    },
    25: {
        "upgrades": {"monument": {"years": (12, 16)}},
        "blocks": [],
        "text": "Monuments last 12 to 16 years",
    },
}

# The chance of each setback, every turn. At most one happens per turn.
SETBACK_CHANCES = {
    "famine": 1 / 15,
    "storm": 1 / 20,
    "earthquake": 1 / 50,
}
STORM_HOUSES_LOST = 1

# What can strike in each year after the last turn. At most one happens per year.
#   chance:         how likely it is every year
#   buildings_lost: how many standing buildings it destroys, at random
YEAR_SETBACKS = {
    "storm": {"chance": 1 / 20, "buildings_lost": 1},
    "earthquake": {"chance": 1 / 50, "buildings_lost": 1},
    "war": {"chance": 1 / 50, "buildings_lost": 3},
}

# How wide the headings are in the terminal version.
LINE_WIDTH = 50

# The window in the pygame version. Sizes and positions are in pixels, and a
# position is (from the left, from the top).
WINDOW_SIZE = (1000, 720)
FRAMES_PER_SECOND = 60
SMALL_TEXT_SIZE = 20
TEXT_SIZE = 24
HEADING_SIZE = 34
BIG_TEXT_SIZE = 48
LINE_HEIGHT = 25

TURN_POSITION = (20, 20)
BEST_POSITION = (492, 26)

# The row of boxes that shows your resources.
RESOURCES_POSITION = (20, 50)
RESOURCE_BOX_SIZE = (116, 38)
RESOURCE_BOX_GAP = 6
RESOURCE_BOX_COLOR = (40, 43, 54)
RESOURCE_COLORS = {
    "food": (140, 194, 100),
    "wood": (185, 131, 80),
    "stone": (174, 180, 191),
    "gold": (242, 201, 76),
    "science": (111, 168, 240),
}
SQUARE_SIZE = 0.75  # the colored square beside a number, compared to the text's height
AMOUNT_GAP = 14  # the space between one amount and the next


# The big button that moves the game along: roll the dice, end turn, start over.
MAIN_BUTTON_POSITION = (670, 628)
MAIN_BUTTON_SIZE = (310, 72)
MAIN_BUTTON_COLOR = (242, 201, 76)
MAIN_BUTTON_TEXT_COLOR = (51, 41, 10)
RESTING_BUTTON_COLOR = (62, 60, 54)
RESTING_BUTTON_TEXT_COLOR = (150, 146, 130)
REST_SECONDS = 0.3  # buttons ignore clicks for this long, so a double-click counts once

# The tray under the town. It shows the dice and what they brought.
TRAY_POSITION = (20, 500)
TRAY_SIZE = (604, 200)
TRAY_COLOR = (40, 43, 54)
TRAY_TEXT_TOP = 516
TRAY_LEFT = 40  # where text starts when there are no dice
TRAY_RIGHT = 246  # where text starts beside the dice

DICE_POSITION = (40, 564)
DIE_SIZE = 72
DIE_GAP = 28
DIE_COLOR = (246, 241, 228)
BLANK_DIE_COLOR = (58, 62, 76)
DOT_COLOR = (42, 44, 54)
ROLL_SECONDS = 0.7  # how long the dice tumble
SECONDS_PER_FLIP = 0.08  # how often a tumbling die shows a new face
DIE_SPIN = 500  # degrees per second

# How each kind of line in the tray looks.
LINE_STYLES = {
    "big": {"font": "big", "color": (240, 240, 240), "height": 46},
    "normal": {"font": "text", "color": (240, 240, 240), "height": 26},
    "quiet": {"font": "text", "color": (164, 170, 184), "height": 26},
    "good": {"font": "text", "color": (250, 204, 110), "height": 26},
    "warning": {"font": "text", "color": (255, 132, 120), "height": 26},
}

# The cards that announce something. One that waits for OK covers the middle of the
# town. The others sit just above it and fade away by themselves.
CARD_SIZE = (460, 200)
CARD_TOP = 200
SMALL_CARD_SIZE = (460, 76)
SMALL_CARD_TOP = 94
CARD_SECONDS = 2.5
CARD_FADE_SECONDS = 0.5
CARD_COLORS = {
    "bad": {"back": (90, 31, 36), "edge": (232, 104, 95), "text": (255, 236, 232)},
    "good": {"back": (84, 68, 24), "edge": (242, 201, 76), "text": (255, 246, 220)},
    "calm": {"back": (52, 56, 68), "edge": (120, 130, 150), "text": (240, 240, 240)},
}
OK_BUTTON_SIZE = (150, 48)
DIMMED = 150  # how dark the rest of the window gets, from 0 to 255

TABS = ["game", "rules"]
TABS_POSITION = (770, 16)
TAB_SIZE = (102, 34)
TAB_GAP = 6

# The building cards down the right side.
BUILD_HEADING_POSITION = (670, 68)
BUILD_CARDS_POSITION = (670, 96)
BUILD_CARD_SIZE = (310, 58)
BUILD_CARD_GAP = 6
BUILD_CARD_COLOR = (62, 96, 150)
CLOSED_CARD_COLOR = (52, 56, 68)
CLOSED_CARD_ALPHA = 180  # how solid a card you can't use looks, from 0 to 255
PRICE_LEFT = 134  # where the price starts on a card

# The buttons in the tray when you can pick any resource.
PICK_POSITION = (246, 574)
PICK_BUTTON_SIZE = (68, 56)
PICK_BUTTON_GAP = 6
PICK_TEXT_COLOR = (30, 32, 40)

RULES_POSITION = (20, 66)
RULES_SIZE = (940, 634)
RULES_COLUMN_GAP = 40
SCROLL_SPEED = 30

# Colors are (red, green, blue), each from 0 to 255.
BACKGROUND_COLOR = (30, 32, 40)
TAB_COLOR = (62, 96, 150)
OTHER_TAB_COLOR = (52, 56, 68)
TEXT_COLOR = (240, 240, 240)
QUIET_TEXT_COLOR = (164, 170, 184)
WARNING_TEXT_COLOR = (255, 132, 120)
RULES_HEADING_COLOR = (250, 204, 110)
SCROLLBAR_COLOR = (120, 130, 150)

# The town. A tile is a square of land, which looks like a diamond on the screen.
TOWN_POSITION = (20, 90)
TOWN_SIZE = (604, 400)
TOWN_CENTER = (302, 220)  # the middle of the land, inside the town's picture
LAND_WIDTH = 585  # the land always fills this, so more tiles means smaller ones
TILE_HEIGHT = 0.5  # how tall a tile looks, compared to its width
TOWN_COLUMNS = 4  # the board you start with. It grows by a ring whenever it's full
TOWN_ROWS = 3
GROW_SECONDS = 0.6  # how long it takes to zoom out after growing
LAND_THICKNESS = 0.35
GRASS_COLORS = [(118, 166, 88), (110, 158, 82)]
SOIL_COLOR = (138, 102, 72)
YEARS_PER_SECOND = 3  # how fast time passes after the last turn
TREE_EVERY = 3  # one in this many empty tiles has a tree

# What each building looks like: a color for the ground, and blocks to put on it.
# List the blocks at the back first. Lengths are in tiles, so 0.5 is half a tile.
#   at:     the middle of the block. (0, 0) is the tile's back corner, (1, 1) the front
#   size:   how long the block is in each direction along the ground
#   base:   how far off the ground it starts (leave out for 0)
#   height: how tall it is (leave out for 0)
#   roof:   the color of a pointed roof, and roof_height says how tall (leave out for none)
BUILDING_SHAPES = {
    "farm": {
        "ground": (206, 170, 66),
        "blocks": [
            {"at": (0.5, 0.2), "size": (0.9, 0.06), "color": (156, 118, 40)},
            {"at": (0.5, 0.4), "size": (0.9, 0.06), "color": (156, 118, 40)},
            {"at": (0.5, 0.6), "size": (0.9, 0.06), "color": (156, 118, 40)},
            {"at": (0.5, 0.8), "size": (0.9, 0.06), "color": (156, 118, 40)},
            {
                "at": (0.25, 0.7), "size": (0.26, 0.26), "height": 0.22, "color": (196, 62, 50),
                "roof": (120, 38, 32), "roof_height": 0.2,
            },
        ],
    },
    "house": {
        "ground": (170, 164, 130),
        "blocks": [
            {
                "at": (0.5, 0.5), "size": (0.5, 0.5), "height": 0.3, "color": (238, 216, 180),
                "roof": (186, 78, 54), "roof_height": 0.4,
            },
        ],
    },
    "library": {
        "ground": (170, 164, 130),
        "blocks": [
            {"at": (0.5, 0.5), "size": (0.74, 0.74), "height": 0.1, "color": (190, 188, 178)},
            {
                "at": (0.5, 0.5), "size": (0.56, 0.56), "base": 0.1, "height": 0.4,
                "color": (228, 226, 216),
                "roof": (72, 94, 180), "roof_height": 0.32,
            },
        ],
    },
    "monument": {
        "ground": (170, 164, 130),
        "blocks": [
            {"at": (0.5, 0.5), "size": (0.6, 0.6), "height": 0.1, "color": (150, 148, 162)},
            {
                "at": (0.5, 0.5), "size": (0.18, 0.18), "base": 0.1, "height": 0.85,
                "color": (218, 216, 224),
                "roof": (240, 210, 110), "roof_height": 0.22,
            },
        ],
    },
    "hall": {
        "ground": (170, 164, 130),
        "blocks": [
            {"at": (0.5, 0.5), "size": (0.74, 0.74), "height": 0.3, "color": (196, 168, 208)},
            {
                "at": (0.5, 0.5), "size": (0.34, 0.34), "base": 0.3, "height": 0.36,
                "color": (176, 144, 190),
                "roof": (112, 62, 136), "roof_height": 0.36,
            },
        ],
    },
    "lumber mill": {
        "ground": (96, 146, 84),
        "blocks": [
            {
                "at": (0.38, 0.45), "size": (0.46, 0.46), "height": 0.26, "color": (156, 108, 66),
                "roof": (98, 66, 42), "roof_height": 0.28,
            },
            {
                "at": (0.82, 0.2), "size": (0.24, 0.24), "base": 0.1, "color": (40, 108, 64),
                "roof": (40, 108, 64), "roof_height": 0.5,
            },
            {
                "at": (0.84, 0.52), "size": (0.24, 0.24), "base": 0.1, "color": (40, 108, 64),
                "roof": (40, 108, 64), "roof_height": 0.4,
            },
            {"at": (0.45, 0.88), "size": (0.4, 0.12), "height": 0.1, "color": (206, 158, 100)},
        ],
    },
    "stone quarry": {
        "ground": (140, 142, 144),
        "blocks": [
            {"at": (0.3, 0.3), "size": (0.26, 0.26), "height": 0.36, "color": (184, 188, 194)},
            {"at": (0.68, 0.26), "size": (0.24, 0.24), "height": 0.22, "color": (184, 188, 194)},
            {"at": (0.28, 0.7), "size": (0.22, 0.22), "height": 0.16, "color": (184, 188, 194)},
            {"at": (0.7, 0.7), "size": (0.28, 0.28), "height": 0.12, "color": (184, 188, 194)},
        ],
    },
    "gold mine": {
        "ground": (150, 128, 100),
        "blocks": [
            {
                "at": (0.42, 0.42), "size": (0.74, 0.74), "height": 0.06, "color": (126, 96, 72),
                "roof": (126, 96, 72), "roof_height": 0.8,
            },
            {"at": (0.42, 0.74), "size": (0.2, 0.14), "height": 0.26, "color": (48, 38, 34)},
            {"at": (0.86, 0.5), "size": (0.12, 0.12), "height": 0.1, "color": (252, 208, 62)},
            {"at": (0.88, 0.8), "size": (0.12, 0.12), "height": 0.1, "color": (252, 208, 62)},
            {"at": (0.7, 0.9), "size": (0.12, 0.12), "height": 0.1, "color": (252, 208, 62)},
        ],
    },
}
TREE_BLOCKS = [
    {"at": (0.5, 0.5), "size": (0.07, 0.07), "height": 0.12, "color": (92, 62, 38)},
    {
        "at": (0.5, 0.5), "size": (0.3, 0.3), "base": 0.12, "color": (40, 108, 64),
        "roof": (40, 108, 64), "roof_height": 0.5,
    },
]
