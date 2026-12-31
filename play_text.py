"""Play the game in the terminal. Run with: uv run play_text.py"""

from collections import Counter

import best_score
import config
import game


def show_heading(text):
    """Print a line across the screen with `text` in the middle."""
    print()
    print(f" {text} ".center(config.LINE_WIDTH, "="))


def plural(name, amount):
    """Return the name to use for this many of something: 1 library, 2 libraries."""
    if amount == 1 or name in config.RESOURCES:
        return name
    return name[:-1] + "ies" if name.endswith("y") else name + "s"


def describe(amounts):
    """Turn {"wood": 2, "stone": 1} into "2 wood, 1 stone"."""
    return ", ".join(f"{amount} {plural(name, amount)}" for name, amount in amounts.items())


def describe_fallen(event):
    """Say which buildings fell, like "2 houses, 1 hall"."""
    return describe(Counter(building.name for building in event.fallen))


def describe_event(event):
    """Say what fell in one of the years after the last turn."""
    if event.cause == "age":
        return f"Year {max(0, event.year)}: a {event.fallen[0].name} falls"
    return f"Year {max(0, event.year)}: {event.cause.upper()}! You lose {describe_fallen(event)}."


def show_player(player):
    """Print the player's resources in columns, then any buildings."""
    print()
    print("".join(name.rjust(9) for name in player.resources))
    print("".join(str(amount).rjust(9) for amount in player.resources.values()))
    print()
    owned = [f"{name} x{count}" for name, count in player.buildings.items() if count > 0]
    if owned:
        print(f"  Buildings: {', '.join(owned)}")
        print()


def ask_for_resource():
    """Ask which resource to take, until the answer is a real one."""
    options = ", ".join(config.RESOURCES)
    while True:
        choice = input(f"Pick a resource ({options}): ").strip().lower()
        if choice in config.RESOURCES:
            return choice
        print("That isn't one of the resources.")


def ask_for_building(options):
    """Ask what to build. Return None if the player is finished."""
    print("  You can build:")
    for name in options:
        print(f"    {name.ljust(14)}{describe(config.BUILDINGS[name]['cost'])}")
    print()
    while True:
        choice = input("Build what? (Enter to finish) ").strip().lower()
        if choice == "":
            return None
        if choice in options:
            return choice
        print("You can't build that right now.")


def build_step(player):
    """Let the player build until they stop or can't afford anything."""
    while options := game.available_buildings(player):
        choice = ask_for_building(options)
        if choice is None:
            return
        turns_before = player.extra_turns
        game.build(player, choice)
        print()
        print(f"  You built a {choice}.")
        if player.extra_turns > turns_before:
            print("  *** You get an extra turn! ***")
        show_player(player)


def suffer_setback(player, setback):
    """Apply a setback to the player and tell them what it cost."""
    lost = game.apply_setback(player, setback)
    print()
    print(f"  *** {setback.upper()}! You lose {describe(lost) or 'nothing'}. ***")
    print()


def show_new_tiers(player, old_tiers):
    """Announce any science tiers the player has just reached."""
    for level in game.reached_tiers(player):
        if level not in old_tiers:
            print(f"  *** SCIENCE {level}! {config.SCIENCE_TIERS[level]['text']}. ***")


def feed_step(player):
    """Feed the player's people and tell them if anyone went hungry."""
    needed = game.food_needed(player)
    short = game.feed(player)
    if short:
        lost = short * config.YEARS_LOST_PER_UNPAID_FOOD
        print(f"  Your people need {needed} food. You're {short} short: -{lost} to your score")
        print(f"  While they're hungry, you can only build: {', '.join(config.HUNGRY_CAN_BUILD)}")
    else:
        print(f"  Your people eat {needed} food")


def show_ending(player):
    """Print each building falling, then how long the civilization lasted.

    Return the years it lasted.
    """
    ending = game.play_out_years(player)
    for event in ending.events:
        print(f"  {describe_event(event)}")
    print()
    print(f"  Years from buildings    {ending.building_years:>4}")
    print(f"  Years from science      {game.science_years(player):>4}")
    print(f"  Years from stored food  {game.food_years(player):>4}")
    print(f"  Years lost to hunger    {-game.hunger_years(player):>4}")
    print(f"  Years lost to setbacks  {-ending.setback_years:>4}")
    print(f"  Years it lasted         {ending.lasted:>4}")
    return ending.lasted


def show_best(lasted):
    """Say if this is a new best score, or what the best one is."""
    print()
    if best_score.save_if_best(lasted):
        print("  *** NEW BEST! ***")
    else:
        print(f"  Your best               {best_score.load_best():>4}")


def take_turn(player):
    """Play one turn for the person at the keyboard."""
    old_tiers = game.reached_tiers(player)
    input("Press Enter to roll ")
    dice = game.roll_dice(config.DICE_PER_ROLL)
    print()
    print(f"  You rolled {dice[0]} + {dice[1]} = {sum(dice)}")

    resource = game.resource_for_roll(dice)
    if resource == "any":
        resource = ask_for_resource()

    amount = game.collect_roll(player, resource)
    print(f"  You get {amount} {resource}")
    bonuses = game.collect_bonuses(player)
    if bonuses:
        print(f"  Your buildings make {describe(bonuses)}")
    show_new_tiers(player, old_tiers)
    feed_step(player)
    show_player(player)

    build_step(player)


def main():
    state = game.new_game()
    print(f"You start with {config.STARTING_FOOD} food.")
    best = best_score.load_best()
    if best:
        print(f"Years to beat: {best}")

    while not game.is_over(state):
        show_heading(f"Turn {state.turn} of {game.total_turns(state)}")
        setback = game.roll_setback()
        for player in state.players:
            if setback:
                suffer_setback(player, setback)
            take_turn(player)
        game.end_turn(state)

    show_heading("The years go by")
    for player in state.players:
        show_player(player)
        lasted = show_ending(player)
        if player is state.players[0]:  # the person playing, not a bot
            show_best(lasted)


if __name__ == "__main__":
    main()
