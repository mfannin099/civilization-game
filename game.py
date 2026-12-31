"""Rules for the civilization dice game. No printing or input in this file."""

import random
from dataclasses import dataclass

TOTAL_TURNS = 15
STARTING_FOOD = 2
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

# Change, add or remove a building here. Nothing else mentions them by name.
#   cost:     what you pay once
#   requires: buildings you must already own (you keep them)
#   per_turn: resources it gives you every turn
#   per_roll: how much it adds to what each roll pays
#   points:   what it is worth at the end
BUILDINGS = {
    "farm": {
        "cost": {"wood": 2},
        "requires": {},
        "per_turn": {"food": 1},
        "per_roll": 0,
        "points": 0,
    },
    "house": {
        "cost": {"wood": 2, "stone": 1},
        "requires": {},
        "per_turn": {},
        "per_roll": 1,
        "points": 0,
    },
    "library": {
        "cost": {"stone": 2, "gold": 1},
        "requires": {},
        "per_turn": {"science": 1},
        "per_roll": 0,
        "points": 0,
    },
    "monument": {
        "cost": {"stone": 6, "gold": 4},
        "requires": {},
        "per_turn": {},
        "per_roll": 0,
        "points": 5,
    },
    "hall": {
        "cost": {"wood": 4, "gold": 1},
        "requires": {},
        "per_turn": {},
        "per_roll": 0,
        "points": 2,
    },
    "stone quarry": {
        "cost": {"wood": 3},
        "requires": {"farm": 2, "house": 3},
        "per_turn": {"stone": 2},
        "per_roll": 0,
        "points": 0,
    },
    "gold mine": {
        "cost": {"wood": 3, "stone": 2},
        "requires": {"farm": 4, "house": 7},
        "per_turn": {"gold": 2},
        "per_roll": 0,
        "points": 0,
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
    """What one player owns: how many of each resource and building."""

    resources: dict[str, int]
    buildings: dict[str, int]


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
    return sum(BUILDINGS[name]["points"] * count for name, count in player.buildings.items())


# Setbacks


def roll_setback():
    """Return the name of this turn's setback, or None if nothing happens."""
    names = [*SETBACK_CHANCES, None]
    chances = [*SETBACK_CHANCES.values(), 1 - sum(SETBACK_CHANCES.values())]
    return random.choices(names, chances)[0]


def apply_setback(player, setback):
    """Take away what the setback costs the player. Return what they lost."""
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
        amount += BUILDINGS[name]["per_roll"] * count

    player.resources[resource] += amount
    return amount


def collect_bonuses(player):
    """Give the player what their buildings make each turn. Return the amounts."""
    bonuses = {}
    for name, count in player.buildings.items():
        for resource, amount in BUILDINGS[name]["per_turn"].items():
            if count > 0:
                bonuses[resource] = bonuses.get(resource, 0) + amount * count

    for resource, amount in bonuses.items():
        player.resources[resource] += amount
    return bonuses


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
    """Return True if the building is unlocked and the player can pay for it."""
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
