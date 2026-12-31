"""Play the game in the terminal. Run with: uv run play_text.py"""

import game


def describe(amounts):
    """Turn {"wood": 2, "stone": 1} into "2 wood, 1 stone"."""
    return ", ".join(f"{amount} {name}" for name, amount in amounts.items())


def show_player(player):
    """Print the player's resources, and their buildings if they have any."""
    print(f"Resources: {describe(player.resources)}")
    owned = {name: count for name, count in player.buildings.items() if count > 0}
    if owned:
        print(f"Buildings: {describe(owned)}")


def ask_for_resource():
    """Ask which resource to take, until the answer is a real one."""
    options = ", ".join(game.RESOURCES)
    while True:
        choice = input(f"Pick a resource ({options}): ").strip().lower()
        if choice in game.RESOURCES:
            return choice
        print("That isn't one of the resources.")


def ask_for_building(options):
    """Ask what to build. Return None if the player is finished."""
    print("You can build:")
    for name in options:
        print(f"  {name}: {describe(game.BUILDINGS[name]['cost'])}")
    while True:
        choice = input("Build what? (Enter to finish) ").strip().lower()
        if choice == "":
            return None
        if choice in options:
            return choice
        print("You can't build that right now.")


def build_step(player):
    """Let the player build until they stop or can't afford anything."""
    while options := game.affordable_buildings(player):
        choice = ask_for_building(options)
        if choice is None:
            return
        game.build(player, choice)
        print(f"You built a {choice}.")
        show_player(player)


def take_turn(player):
    """Play one turn for the person at the keyboard."""
    input("Press Enter to roll ")
    dice = game.roll_dice(game.DICE_PER_ROLL)
    print(f"You rolled {dice[0]} + {dice[1]} = {sum(dice)}")

    resource = game.resource_for_roll(dice)
    if resource == "any":
        resource = ask_for_resource()

    amount = game.collect_roll(player, resource)
    print(f"You get {amount} {resource}")
    bonuses = game.collect_bonuses(player)
    if bonuses:
        print(f"Your buildings make {describe(bonuses)}")
    show_player(player)

    build_step(player)


def main():
    state = game.new_game()

    while not game.is_over(state):
        print(f"\nTurn {state.turn} of {game.TOTAL_TURNS}")
        for player in state.players:
            take_turn(player)
        game.end_turn(state)

    print("\nGame over. You finished with:")
    for player in state.players:
        show_player(player)
        print(f"Points from buildings: {game.building_points(player)}")


if __name__ == "__main__":
    main()
