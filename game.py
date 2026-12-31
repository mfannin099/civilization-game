"""Rules for the civilization dice game. No printing or input in this file.

The numbers these rules use are in config.py.
"""

import random
from dataclasses import dataclass

import config


@dataclass
class Player:
    """What one player owns, and how well they have fed their people."""

    resources: dict[str, int]
    buildings: dict[str, int]
    unpaid_food: int = 0
    is_hungry: bool = False
    extra_turns: int = 0


@dataclass
class GameState:
    """Everything the game has to remember."""

    players: list[Player]
    turn: int = 1


# Starting and ending the game


def new_player():
    """Return a player with the starting resources and no buildings."""
    resources = {name: 0 for name in config.RESOURCES}
    resources["food"] = config.STARTING_FOOD
    buildings = {name: 0 for name in config.BUILDINGS}
    return Player(resources, buildings)


def new_game():
    """Return a new game with one player."""
    return GameState(players=[new_player()])


def end_turn(state):
    """Move on to the next turn."""
    state.turn += 1


def total_turns(state):
    """Return how many turns the game has, including any that were added."""
    return config.TOTAL_TURNS + sum(player.extra_turns for player in state.players)


def is_over(state):
    """Return True once every turn has been played."""
    return state.turn > total_turns(state)


# How long the civilization lasts


def roll_lifespans(player):
    """Pick how long each building lasts, and return them in the order they fall.

    Each one is a (building, years) pair, with the shortest years first.
    """
    lifespans = []
    for name, count in player.buildings.items():
        fewest, most = building_settings(player, name)["years"]
        for _ in range(count):
            lifespans.append((name, random.randint(fewest, most)))
    return sorted(lifespans, key=lambda lifespan: lifespan[1])


def building_years(lifespans):
    """Return the years that all the buildings add together."""
    return sum(years for _, years in lifespans)


def science_years(player):
    """Return the years a player gets for the science tiers they reached."""
    return config.YEARS_PER_TIER * len(reached_tiers(player))


def food_years(player):
    """Return the years a player gets for the food they have left."""
    return player.resources["food"] // config.FOOD_PER_EXTRA_YEAR


def hunger_years(player):
    """Return the years a player loses for food they couldn't pay."""
    return config.YEARS_LOST_PER_UNPAID_FOOD * player.unpaid_food


def extra_years(player):
    """Return the years from everything but buildings. It can be below zero."""
    return science_years(player) + food_years(player) - hunger_years(player)


def years_lasted(player, lifespans):
    """Return how many years the civilization lasts, which is the final score."""
    return max(0, building_years(lifespans) + extra_years(player))


def fall_times(player, lifespans):
    """Return (building, year it starts to fade, year it falls) for each building.

    Extra years come first, while the whole town still stands. After hunger the
    first years can be below zero, which means they don't count.
    """
    times = []
    year = extra_years(player)
    for building, years in lifespans:
        times.append((building, year, year + years))
        year += years
    return times


def lose_building(player, building):
    """Take away one building that has fallen."""
    player.buildings[building] -= 1


# Science


def reached_tiers(player):
    """Return the science levels the player has reached, lowest first."""
    return [level for level in config.SCIENCE_TIERS if player.resources["science"] >= level]


def building_settings(player, building):
    """Return a building's settings, including the player's science upgrades."""
    settings = dict(config.BUILDINGS[building])
    for level in reached_tiers(player):
        settings.update(config.SCIENCE_TIERS[level]["upgrades"].get(building, {}))
    return settings


def is_protected(player, setback):
    """Return True if the player's science stops this setback."""
    return any(setback in config.SCIENCE_TIERS[level]["blocks"] for level in reached_tiers(player))


# Setbacks


def roll_setback():
    """Return the name of this turn's setback, or None if nothing happens."""
    names = [*config.SETBACK_CHANCES, None]
    chances = [*config.SETBACK_CHANCES.values(), 1 - sum(config.SETBACK_CHANCES.values())]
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
        lost = min(config.STORM_HOUSES_LOST, player.buildings["house"])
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
    return [random.choice(config.DIE_FACES) for _ in range(count)]


def resource_for_roll(dice):
    """Return the resource that the total of `dice` pays."""
    return config.RESOURCE_FOR_TOTAL[sum(dice)]


def collect_roll(player, resource):
    """Give the player what a roll pays. Return the amount."""
    amount = config.RESOURCES_PER_ROLL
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
    needed = config.FOOD_PER_TURN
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
    cost = config.BUILDINGS[building]["cost"]
    return all(player.resources[resource] >= amount for resource, amount in cost.items())


def is_unlocked(player, building):
    """Return True if the player owns the buildings this one requires."""
    requires = config.BUILDINGS[building]["requires"]
    return all(player.buildings[name] >= count for name, count in requires.items())


def can_build(player, building):
    """Return True if the building is unlocked, affordable and allowed this turn."""
    if player.is_hungry and building not in config.HUNGRY_CAN_BUILD:
        return False
    return is_unlocked(player, building) and can_afford(player, building)


def available_buildings(player):
    """Return the names of the buildings the player can build now."""
    return [name for name in config.BUILDINGS if can_build(player, name)]


def build(player, building):
    """Pay for a building and add it to what the player owns."""
    if not can_build(player, building):
        raise ValueError(f"The player can't build a {building} right now")

    for resource, amount in config.BUILDINGS[building]["cost"].items():
        player.resources[resource] -= amount
    player.buildings[building] += 1

    extra_turns = player.extra_turns + config.BUILDINGS[building]["extra_turns"]
    player.extra_turns = min(extra_turns, config.MOST_EXTRA_TURNS)
