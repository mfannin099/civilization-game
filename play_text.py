"""Play the game in the terminal. Run with: uv run play_text.py"""

import game


def main():
    dice = game.roll_dice(game.DICE_PER_ROLL)
    resource = game.resource_for_roll(dice)

    print(f"You rolled {dice[0]} + {dice[1]} = {sum(dice)}")
    print(f"You get {game.RESOURCES_PER_ROLL} {resource}")


if __name__ == "__main__":
    main()
