"""Rules for the civilization dice game. No printing or input in this file."""

import random
from dataclasses import dataclass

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
BUILDINGS = {
    "farm": {
        "cost": {"wood": 2},
        "requires": {},
        "per_turn": {"food": 1},
        "per_roll": 0,
        "food_needed": 0,
        "points": 0,
    },
    "house": {
        "cost": {"wood": 2, "stone": 1},
        "requires": {},
        "per_turn": {},
        "per_roll": 1,
        "food_needed": 1,
        "points": 0,
    },
    "library": {
        "cost": {"stone": 4, "gold": 1},
        "requires": {},
        "per_turn": {"science": 1},
        "per_roll": 0,
        "food_needed": 0,
        "points": 0,
    },
    "monument": {
        "cost": {"stone": 6, "gold": 4},
        "requires": {},
        "per_turn": {},
        "per_roll": 0,
        "food_needed": 0,
        "points": 5,
    },
    "hall": {
        "cost": {"wood": 4, "gold": 1},
        "requires": {},
        "per_turn": {},
        "per_roll": 0,
        "food_needed": 0,
        "points": 2,
    },
    "lumber mill": {
        "cost": {"stone": 4},
        "requires": {},
        "per_turn": {"wood": 1},
        "per_roll": 0,
        "food_needed": 0,
        "points": 0,
    },
    "stone quarry": {
        "cost": {"wood": 3},
        "requires": {"farm": 2, "house": 3},
        "per_turn": {"stone": 2},
        "per_roll": 0,
        "food_needed": 0,
        "points": 0,
    },
    "gold mine": {
        "cost": {"wood": 3, "stone": 2},
        "requires": {"farm": 4, "house": 6},
        "per_turn": {"gold": 2},
        "per_roll": 0,
        "food_needed": 0,
        "points": 0,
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


@dataclass
class Player:
    """What one player owns, and how well they have fed their people."""

    resources: dict[str, int]
    buildings: dict[str, int]
    unpaid_food: int = 0
    is_hungry: bool = False


@dataclass
class GameState:
    """Everything the game has to remember."""

    players: list[Player]
    turn: int = 1


# Starting and ending the game


def new_player():
    """Return a player with the starting resources and no buildings."""
    resources = {name: 0 for name in RESOURCES}
    resources["food"] = STARTING_FOOD
    buildings = {name: 0 for name in BUILDINGS}
    return Player(resources, buildings)


def new_game():
    """Return a new game with one player."""
    return GameState(players=[new_player()])


def end_turn(state):
    """Move on to the next turn."""
    state.turn += 1


def is_over(state):
    """Return True once every turn has been played."""
    return state.turn > TOTAL_TURNS


def building_points(player):
    """Return the points a player's buildings are worth."""
    points = 0
    for name, count in player.buildings.items():
        points += building_settings(player, name)["points"] * count
    return points


def science_points(player):
    """Return the points a player gets for the science tiers they reached."""
    return POINTS_PER_TIER * len(reached_tiers(player))


def hunger_points(player):
    """Return the points a player loses for food they couldn't pay."""
    return POINTS_LOST_PER_UNPAID_FOOD * player.unpaid_food


def final_score(player):
    """Return the player's score. It can be below zero."""
    return building_points(player) + science_points(player) - hunger_points(player)


# Science


def reached_tiers(player):
    """Return the science levels the player has reached, lowest first."""
    return [level for level in SCIENCE_TIERS if player.resources["science"] >= level]


def building_settings(player, building):
    """Return a building's settings, including the player's science upgrades."""
    settings = dict(BUILDINGS[building])
    for level in reached_tiers(player):
        settings.update(SCIENCE_TIERS[level]["upgrades"].get(building, {}))
    return settings


def is_protected(player, setback):
    """Return True if the player's science stops this setback."""
    return any(setback in SCIENCE_TIERS[level]["blocks"] for level in reached_tiers(player))


# Setbacks


def roll_setback():
    """Return the name of this turn's setback, or None if nothing happens."""
    names = [*SETBACK_CHANCES, None]
    chances = [*SETBACK_CHANCES.values(), 1 - sum(SETBACK_CHANCES.values())]
    return random.choices(names, chances)[0]


def apply_setback(player, setback):
    """Take away what the setback costs the player. Return what they lost."""
    if is_protected(player, setback):
        return {}

    if setback == "famine":
        lost = player.resources["food"] // 2
        player.resources["food"] -= lost
        return {"food": lost} if lost else {}

    if setback == "storm":
        lost = min(STORM_HOUSES_LOST, player.buildings["house"])
        player.buildings["house"] -= lost
        return {"house": lost} if lost else {}

    if setback == "earthquake":
        owned = [name for name, count in player.buildings.items() for _ in range(count)]
        if not owned:
            return {}
        building = random.choice(owned)
        player.buildings[building] -= 1
        return {building: 1}

    raise ValueError(f"Unknown setback: {setback}")


# Rolling and collecting


def roll_dice(count):
    """Roll `count` dice and return the number each one landed on."""
    return [random.choice(DIE_FACES) for _ in range(count)]


def resource_for_roll(dice):
    """Return the resource that the total of `dice` pays."""
    return RESOURCE_FOR_TOTAL[sum(dice)]


def collect_roll(player, resource):
    """Give the player what a roll pays. Return the amount."""
    amount = RESOURCES_PER_ROLL
    for name, count in player.buildings.items():
        amount += building_settings(player, name)["per_roll"] * count

    player.resources[resource] += amount
    return amount


def collect_bonuses(player):
    """Give the player what their buildings make each turn. Return the amounts."""
    bonuses = {}
    for name, count in player.buildings.items():
        for resource, amount in building_settings(player, name)["per_turn"].items():
            if count > 0:
                bonuses[resource] = bonuses.get(resource, 0) + amount * count

    for resource, amount in bonuses.items():
        player.resources[resource] += amount
    return bonuses


# Feeding


def food_needed(player):
    """Return how much food the player's people need each turn."""
    needed = FOOD_PER_TURN
    for name, count in player.buildings.items():
        needed += building_settings(player, name)["food_needed"] * count
    return needed


def feed(player):
    """Pay this turn's food. Return how much the player couldn't pay."""
    needed = food_needed(player)
    paid = min(needed, player.resources["food"])
    player.resources["food"] -= paid
    short = needed - paid
    player.unpaid_food += short
    player.is_hungry = short > 0
    return short


# Building


def can_afford(player, building):
    """Return True if the player has everything the building costs."""
    cost = BUILDINGS[building]["cost"]
    return all(player.resources[resource] >= amount for resource, amount in cost.items())


def is_unlocked(player, building):
    """Return True if the player owns the buildings this one requires."""
    requires = BUILDINGS[building]["requires"]
    return all(player.buildings[name] >= count for name, count in requires.items())


def can_build(player, building):
    """Return True if the building is unlocked, affordable and allowed this turn."""
    if player.is_hungry and building not in HUNGRY_CAN_BUILD:
        return False
    return is_unlocked(player, building) and can_afford(player, building)


def available_buildings(player):
    """Return the names of the buildings the player can build now."""
    return [name for name in BUILDINGS if can_build(player, name)]


def build(player, building):
    """Pay for a building and add it to what the player owns."""
    if not can_build(player, building):
        raise ValueError(f"The player can't build a {building} right now")

    for resource, amount in BUILDINGS[building]["cost"].items():
        player.resources[resource] -= amount
    player.buildings[building] += 1
