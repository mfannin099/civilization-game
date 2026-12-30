"""Rules for the civilization dice game. No printing or input in this file."""

import random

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


def roll_dice(count):
    """Roll `count` dice and return the number each one landed on."""
    return [random.choice(DIE_FACES) for _ in range(count)]


def resource_for_roll(dice):
    """Return the resource that the total of `dice` pays."""
    return RESOURCE_FOR_TOTAL[sum(dice)]
