"""Every number and table you can change to rebalance the game.

When you change something here, update rules.md to match.
"""

TOTAL_TURNS = 15
STARTING_FOOD = 2
FOOD_PER_TURN = 1
POINTS_LOST_PER_UNPAID_FOOD = 1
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
#   points:   what it is worth at the end
#   color:    its color on the board, as (red, green, blue)
BUILDINGS = {
    "farm": {
        "cost": {"wood": 2},
        "requires": {},
        "per_turn": {"food": 1},
        "per_roll": 0,
        "food_needed": 0,
        "points": 0,
        "color": (135, 108, 25),
    },
    "house": {
        "cost": {"wood": 2, "stone": 1},
        "requires": {},
        "per_turn": {},
        "per_roll": 1,
        "food_needed": 1,
        "points": 0,
        "color": (165, 78, 58),
    },
    "library": {
        "cost": {"stone": 4, "gold": 1},
        "requires": {},
        "per_turn": {"science": 1},
        "per_roll": 0,
        "food_needed": 0,
        "points": 0,
        "color": (80, 98, 180),
    },
    "monument": {
        "cost": {"stone": 6, "gold": 4},
        "requires": {},
        "per_turn": {},
        "per_roll": 0,
        "food_needed": 0,
        "points": 5,
        "color": (105, 108, 125),
    },
    "hall": {
        "cost": {"wood": 4, "gold": 1},
        "requires": {},
        "per_turn": {},
        "per_roll": 0,
        "food_needed": 0,
        "points": 2,
        "color": (130, 80, 150),
    },
    "lumber mill": {
        "cost": {"stone": 4},
        "requires": {},
        "per_turn": {"wood": 1},
        "per_roll": 0,
        "food_needed": 0,
        "points": 0,
        "color": (120, 84, 54),
    },
    "stone quarry": {
        "cost": {"wood": 3},
        "requires": {"farm": 2, "house": 3},
        "per_turn": {"stone": 2},
        "per_roll": 0,
        "food_needed": 0,
        "points": 0,
        "color": (96, 104, 112),
    },
    "gold mine": {
        "cost": {"wood": 3, "stone": 2},
        "requires": {"farm": 4, "house": 6},
        "per_turn": {"gold": 2},
        "per_roll": 0,
        "food_needed": 0,
        "points": 0,
        "color": (160, 95, 10),
    },
}

# All you can build on a turn when you couldn't pay all your food.
HUNGRY_CAN_BUILD = ["farm"]

# What you unlock at each science level. Science is never spent.
#   upgrades: building settings that replace the ones in BUILDINGS
#   blocks:   setbacks that can no longer hurt you
#   text:     what to tell the player, so keep it in step with the numbers
POINTS_PER_TIER = 1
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
        "upgrades": {"hall": {"points": 3}},
        "blocks": [],
        "text": "Halls are worth 3 points",
    },
    25: {
        "upgrades": {"monument": {"points": 8}},
        "blocks": [],
        "text": "Monuments are worth 8 points",
    },
}

# The chance of each setback, every turn. At most one happens per turn.
SETBACK_CHANCES = {
    "famine": 1 / 15,
    "storm": 1 / 20,
    "earthquake": 1 / 50,
}
STORM_HOUSES_LOST = 1

# How wide the headings are in the terminal version.
LINE_WIDTH = 50

# The window in the pygame version. Sizes and positions are in pixels, and a
# position is (from the left, from the top).
WINDOW_SIZE = (1000, 720)
FRAMES_PER_SECOND = 60
TEXT_SIZE = 24
HEADING_SIZE = 34
PLOT_TEXT_SIZE = 18
LINE_HEIGHT = 25

TURN_POSITION = (20, 20)
RESOURCES_POSITION = (20, 66)
RESOURCE_WIDTH = 118
BUILDINGS_POSITION = (20, 494)
MESSAGES_POSITION = (20, 530)
MESSAGES_SHOWN = 7

# The board: how many plots it has, and how big each one is.
BOARD_POSITION = (20, 104)
BOARD_COLUMNS = 8
BOARD_ROWS = 5
PLOT_SIZE = 72
PLOT_GAP = 4

PROMPT_POSITION = (670, 66)
BUTTONS_POSITION = (670, 104)
BUTTON_SIZE = (310, 36)
BUTTON_GAP = 6

# Colors are (red, green, blue), each from 0 to 255.
BACKGROUND_COLOR = (30, 32, 40)
EMPTY_PLOT_COLOR = (52, 66, 54)
BUTTON_COLOR = (62, 96, 150)
TEXT_COLOR = (240, 240, 240)
