"""Draws the dice for the window version. It only draws, so nothing here rolls them."""

import random

import pygame

import config

# Draw this many times too big, then shrink the picture to get smooth edges.
SMOOTHING = 3

# Where the dots go on each face, as (across, down) from 0 to 1.
DOTS = {
    1: [(0.5, 0.5)],
    2: [(0.25, 0.25), (0.75, 0.75)],
    3: [(0.25, 0.25), (0.5, 0.5), (0.75, 0.75)],
    4: [(0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75)],
    5: [(0.25, 0.25), (0.75, 0.25), (0.5, 0.5), (0.25, 0.75), (0.75, 0.75)],
    6: [(0.25, 0.22), (0.75, 0.22), (0.25, 0.5), (0.75, 0.5), (0.25, 0.78), (0.75, 0.78)],
}


def draw_die(screen, center, number, angle=0):
    """Draw one die, turned by `angle` degrees. Without a number it's blank."""
    size = config.DIE_SIZE * SMOOTHING
    picture = pygame.Surface((size, size), pygame.SRCALPHA)
    color = config.DIE_COLOR if number else config.BLANK_DIE_COLOR
    pygame.draw.rect(picture, color, picture.get_rect(), border_radius=size // 6)
    for across, down in DOTS.get(number, []):
        dot = (across * size, down * size)
        pygame.draw.circle(picture, config.DOT_COLOR, dot, size * 0.09)

    turned = pygame.transform.rotozoom(picture, angle, 1 / SMOOTHING)
    screen.blit(turned, turned.get_rect(center=center))


def draw_dice(screen, dice, seconds_left):
    """Draw every die. They tumble until `seconds_left` reaches 0, then lie still.

    `dice` holds the numbers they land on, or is empty before a roll.
    """
    left, top = config.DICE_POSITION
    flips_left = int(seconds_left / config.SECONDS_PER_FLIP)
    for index in range(config.DICE_PER_ROLL):
        number = dice[index] if dice else None
        angle = 0
        if dice and seconds_left > 0:
            # The same seed gives the same face, so it only changes on each flip.
            number = random.Random(f"{index} {flips_left}").choice(config.DIE_FACES)
            direction = 1 if index % 2 == 0 else -1
            angle = direction * seconds_left * config.DIE_SPIN
        middle = config.DIE_SIZE / 2
        center = (left + index * (config.DIE_SIZE + config.DIE_GAP) + middle, top + middle)
        draw_die(screen, center, number, angle)
