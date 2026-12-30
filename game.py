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


@dataclass
class Player:
    """What one player owns."""

    resources: dict[str, int]


@dataclass
class GameState:
    """Everything the game has to remember."""

    players: list[Player]
    turn: int = 1


def new_player():
    """Return a player with the starting resources."""
    resources = {name: 0 for name in RESOURCES}
    resources["food"] = STARTING_FOOD
    return Player(resources)


def new_game():
    """Return a new game with one player."""
    return GameState(players=[new_player()])


def roll_dice(count):
    """Roll `count` dice and return the number each one landed on."""
    return [random.choice(DIE_FACES) for _ in range(count)]


def resource_for_roll(dice):
    """Return the resource that the total of `dice` pays."""
    return RESOURCE_FOR_TOTAL[sum(dice)]


def collect(player, resource):
    """Add one roll's worth of `resource` to what the player owns."""
    player.resources[resource] += RESOURCES_PER_ROLL


def end_turn(state):
    """Move on to the next turn."""
    state.turn += 1


def is_over(state):
    """Return True once every turn has been played."""
    return state.turn > TOTAL_TURNS
