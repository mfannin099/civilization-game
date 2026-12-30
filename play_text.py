"""Play the game in the terminal. Run with: python play_text.py"""

import game


def main():
    dice = game.roll_dice(game.STARTING_DICE)

    print("You rolled:")
    for face in dice:
        print(f"  {face}")


if __name__ == "__main__":
    main()
