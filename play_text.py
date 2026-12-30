"""Play the game in the terminal. Run with: uv run play_text.py"""

import game


def ask_for_resource():
    """Ask which resource to take, until the answer is a real one."""
    options = ", ".join(game.RESOURCES)
    while True:
        choice = input(f"Pick a resource ({options}): ").strip().lower()
        if choice in game.RESOURCES:
            return choice
        print("That isn't one of the resources.")


def show_resources(player):
    """Print everything the player owns on one line."""
    print(" | ".join(f"{name} {amount}" for name, amount in player.resources.items()))


def take_turn(player):
    """Play one turn for the person at the keyboard."""
    input("Press Enter to roll ")
    dice = game.roll_dice(game.DICE_PER_ROLL)
    print(f"You rolled {dice[0]} + {dice[1]} = {sum(dice)}")

    resource = game.resource_for_roll(dice)
    if resource == "any":
        resource = ask_for_resource()

    game.collect(player, resource)
    print(f"You get {game.RESOURCES_PER_ROLL} {resource}")
    show_resources(player)


def main():
    state = game.new_game()

    while not game.is_over(state):
        print(f"\nTurn {state.turn} of {game.TOTAL_TURNS}")
        for player in state.players:
            take_turn(player)
        game.end_turn(state)

    print("\nGame over. You finished with:")
    for player in state.players:
        show_resources(player)


if __name__ == "__main__":
    main()
