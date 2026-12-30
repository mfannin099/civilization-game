"""Rules for the civilization dice game. No printing or input in this file."""

import random

STARTING_DICE = 3
DIE_FACES = ["food", "wood", "stone", "gold", "science", "any"]


def roll_dice(count):
    """Roll `count` dice and return the face each one landed on."""
    return [random.choice(DIE_FACES) for _ in range(count)]
