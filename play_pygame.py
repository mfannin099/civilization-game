"""Play the game in a window. Run with: uv run play_pygame.py"""

from dataclasses import dataclass, field

import pygame

import best_score
import config
import game
import rules_page
import town
from play_text import describe, describe_event

# The question to show at each step of a turn.
PROMPTS = {
    "roll": "Time to roll",
    "pick": "Pick a resource",
    "build": "Build something?",
    "ending": "The years go by...",
    "over": "Game over",
}


def empty_plots():
    """Return a list with nothing built on any of the town's tiles."""
    return [None] * (config.TOWN_COLUMNS * config.TOWN_ROWS)


@dataclass
class Table:
    """The game, plus what the window has to remember between clicks."""

    state: game.GameState
    step: str = "roll"
    plots: list = field(default_factory=empty_plots)
    messages: list = field(default_factory=list)
    ending: game.Ending | None = None
    events: list = field(default_factory=list)  # what is still to come in the ending
    fall_plots: dict = field(default_factory=dict)
    year: float = 0
    best: int = field(default_factory=best_score.load_best)
    is_new_best: bool = False
    tab: str = "game"
    scroll: int = 0

    @property
    def player(self):
        """The person at the screen. Any other players would be bots."""
        return self.state.players[0]


# Playing a turn


def start_turn(table):
    """Clear the messages, then see if a setback happens."""
    table.step = "roll"
    table.messages = []
    setback = game.roll_setback()
    if setback:
        for player in table.state.players:
            lost = game.apply_setback(player, setback)
            table.messages.append(f"{setback.upper()}! You lose {describe(lost) or 'nothing'}.")
        update_plots(table)


def roll(table):
    """Roll the dice, then collect or ask which resource to take."""
    dice = game.roll_dice(config.DICE_PER_ROLL)
    table.messages.append(f"You rolled {dice[0]} + {dice[1]} = {sum(dice)}")
    resource = game.resource_for_roll(dice)
    if resource == "any":
        table.step = "pick"
    else:
        collect(table, resource)


def collect(table, resource):
    """Take what the roll and the buildings give, then feed everyone."""
    player = table.player
    old_tiers = game.reached_tiers(player)

    amount = game.collect_roll(player, resource)
    table.messages.append(f"You get {amount} {resource}")
    bonuses = game.collect_bonuses(player)
    if bonuses:
        table.messages.append(f"Your buildings make {describe(bonuses)}")
    for level in game.reached_tiers(player):
        if level not in old_tiers:
            table.messages.append(f"SCIENCE {level}! {config.SCIENCE_TIERS[level]['text']}.")

    feed(table)
    table.step = "build"


def feed(table):
    """Feed the player's people and say if anyone went hungry."""
    needed = game.food_needed(table.player)
    short = game.feed(table.player)
    if short:
        lost = short * config.YEARS_LOST_PER_UNPAID_FOOD
        table.messages.append(
            f"Your people need {needed} food. You're {short} short: -{lost} to your score"
        )
        only = ", ".join(config.HUNGRY_CAN_BUILD)
        table.messages.append(f"While they're hungry, you can only build: {only}")
    else:
        table.messages.append(f"Your people eat {needed} food")


def build(table, building):
    """Build something and put it in the town."""
    turns_before = table.player.extra_turns
    game.build(table.player, building)
    table.messages.append(f"You built a {building}.")
    if table.player.extra_turns > turns_before:
        table.messages.append("You get an extra turn!")
    update_plots(table)


def end_turn(table):
    """Start the next turn, or let the years go by if that was the last one."""
    game.end_turn(table.state)
    if game.is_over(table.state):
        start_ending(table)
    else:
        start_turn(table)


def start_ending(table):
    """Decide everything that will happen, and start the clock."""
    table.step = "ending"
    table.ending = game.play_out_years(table.player)
    table.events = list(table.ending.events)
    table.fall_plots = match_plots(table.plots, table.events)

    # Save now, so closing the window early can't lose a new best score.
    table.is_new_best = best_score.save_if_best(table.ending.lasted)

    extra = game.extra_years(table.player)
    table.year = min(0, extra)
    if extra > 0:
        table.messages = [f"Years before anything fades, from food and science: {extra}"]
    elif extra < 0:
        table.messages = [f"Years lost to hunger: {-extra}"]
    else:
        table.messages = []


def pass_time(table, seconds):
    """Move the years on, and take away any buildings whose time has come."""
    table.year += seconds * config.YEARS_PER_SECOND
    while table.events and table.year >= table.events[0].year:
        event = table.events.pop(0)
        table.messages.append(describe_event(event))
        for building in event.fallen:
            game.lose_building(table.player, building.name)
            if building in table.fall_plots:
                table.plots[table.fall_plots[building]] = None

    if not table.events and table.year >= table.ending.lasted:
        table.step = "over"
        table.best = best_score.load_best()
        table.messages = score_lines(table)


def start_over(table):
    """Begin a new game with an empty town."""
    table.state = game.new_game()
    table.plots = empty_plots()
    start_turn(table)


def score_lines(table):
    """Return where the civilization's years came from, then the total."""
    player = table.player
    return [
        f"Years from buildings: {table.ending.building_years}",
        f"Years from science: {game.science_years(player)}",
        f"Years from stored food: {game.food_years(player)}",
        f"Years lost to hunger: {game.hunger_years(player)}",
        f"Years lost to setbacks: {table.ending.setback_years}",
        f"Years your civilization lasted: {table.ending.lasted}",
        "NEW BEST!" if table.is_new_best else f"Your best: {table.best}",
    ]


def last_plot(plots, building):
    """Return the plot furthest from the middle that has this building."""
    return max(index for index, name in enumerate(plots) if name == building)


def match_plots(plots, events):
    """Return which plot each falling building stands on.

    The last buildings to fall get the plots nearest the middle, so the town
    shrinks inwards. In a very full town, the first to fall may have no plot.
    """
    free = list(plots)
    matches = {}
    for event in reversed(events):
        for building in event.fallen:
            if building.name in free:
                matches[building] = free.index(building.name)
                free[matches[building]] = None
    return matches


def fading_plot(table):
    """Return the plot that is fading and how faded it is, from 0 to 1, or None."""
    for event in table.events:
        for building in event.fallen:
            has_started = building.fades_from is not None and building.fades_from <= table.year
            if has_started and building in table.fall_plots:
                faded = (table.year - building.fades_from) / building.lifespan
                return table.fall_plots[building], faded
    return None


def update_plots(table):
    """Make the town match what the player owns.

    A full town stops filling up, but the buildings panel still counts everything.
    """
    plots = table.plots
    for name, count in table.player.buildings.items():
        while plots.count(name) > count:
            plots[last_plot(plots, name)] = None
        while plots.count(name) < count and None in plots:
            plots[plots.index(None)] = name


# Buttons and tabs


def get_choices(table):
    """Return what the player can click at this step."""
    if table.step == "roll":
        return ["roll the dice"]
    if table.step == "pick":
        return config.RESOURCES
    if table.step == "build":
        return [*game.available_buildings(table.player), "end turn"]
    if table.step == "over":
        return ["start over"]
    return []


def make_choice(table, choice):
    """Do what the clicked button says."""
    if table.step == "roll":
        roll(table)
    elif table.step == "pick":
        collect(table, choice)
    elif table.step == "over":
        start_over(table)
    elif choice == "end turn":
        end_turn(table)
    else:
        build(table, choice)


def button_rect(step, index):
    """Return where a button goes. The first one is at the top.

    "Start over" sits under the score instead, so clicking "End turn" twice by
    accident can't skip the score.
    """
    left, top = config.START_OVER_POSITION if step == "over" else config.BUTTONS_POSITION
    width, height = config.BUTTON_SIZE
    return pygame.Rect(left, top + index * (height + config.BUTTON_GAP), width, height)


def clicked_choice(table, position):
    """Return the choice whose button is at `position`, or None."""
    for index, choice in enumerate(get_choices(table)):
        if button_rect(table.step, index).collidepoint(position):
            return choice
    return None


def tab_rect(index):
    """Return where a tab goes. The first one is on the left."""
    left, top = config.TABS_POSITION
    width, height = config.TAB_SIZE
    return pygame.Rect(left + index * (width + config.TAB_GAP), top, width, height)


def handle_click(table, position):
    """Switch tabs or press a button, depending on where the click was."""
    for index, tab in enumerate(config.TABS):
        if tab_rect(index).collidepoint(position):
            table.tab = tab
            return

    if table.tab == "game":
        choice = clicked_choice(table, position)
        if choice is not None:
            make_choice(table, choice)


# Drawing


def draw_text(screen, font, text, position, color=config.TEXT_COLOR):
    """Draw one line of text with its top left corner at `position`."""
    screen.blit(font.render(text, True, color), position)


def draw_top(screen, fonts, table):
    """Draw the turn or the year, and the player's resources."""
    heading = f"Turn {table.state.turn} of {game.total_turns(table.state)}"
    if table.step in ("ending", "over"):
        heading = f"Year {min(max(0, int(table.year)), table.ending.lasted)}"
    draw_text(screen, fonts["heading"], heading, config.TURN_POSITION)
    if table.best:
        draw_text(screen, fonts["text"], f"Years to beat: {table.best}", config.BEST_POSITION)

    left, top = config.RESOURCES_POSITION
    for name, amount in table.player.resources.items():
        draw_text(screen, fonts["text"], f"{name}: {amount}", (left, top))
        left += config.RESOURCE_WIDTH


def draw_tabs(screen, fonts, table):
    """Draw the tabs, with the open one in a brighter color."""
    for index, tab in enumerate(config.TABS):
        rect = tab_rect(index)
        color = config.BUTTON_COLOR if tab == table.tab else config.OTHER_TAB_COLOR
        pygame.draw.rect(screen, color, rect)
        draw_text(screen, fonts["text"], tab.capitalize(), (rect.x + 10, rect.y + 9))


def draw_buttons(screen, fonts, table):
    """Draw the question for this step and a button for each answer."""
    draw_text(screen, fonts["text"], PROMPTS[table.step], config.PROMPT_POSITION)
    for index, choice in enumerate(get_choices(table)):
        rect = button_rect(table.step, index)
        label = choice.capitalize()
        if choice in config.BUILDINGS:
            label += f": {describe(config.BUILDINGS[choice]['cost'])}"
        pygame.draw.rect(screen, config.BUTTON_COLOR, rect)
        draw_text(screen, fonts["text"], label, (rect.x + 10, rect.y + 10))


def draw_counts(screen, fonts, table):
    """Draw how many buildings the player has, in total and of each kind."""
    buildings = table.player.buildings
    left, top = config.COUNTS_POSITION
    total = sum(buildings.values())
    draw_text(screen, fonts["text"], f"Your buildings: {total}", (left, top))
    for index, (name, count) in enumerate(buildings.items()):
        column, row = divmod(index, config.COUNTS_ROWS)
        position = (
            left + column * config.COUNTS_COLUMN_WIDTH,
            top + (row + 1.5) * config.LINE_HEIGHT,
        )
        color = config.TEXT_COLOR if count > 0 else config.DIM_TEXT_COLOR
        draw_text(screen, fonts["text"], f"{name.capitalize()}: {count}", position, color)


def draw_messages(screen, fonts, table):
    """Draw the latest messages."""
    left, top = config.MESSAGES_POSITION
    for message in table.messages[-config.MESSAGES_SHOWN :]:
        draw_text(screen, fonts["text"], message, (left, top))
        top += config.LINE_HEIGHT


def draw(screen, fonts, rules, table):
    """Draw the tab that is open, then show it."""
    screen.fill(config.BACKGROUND_COLOR)
    draw_tabs(screen, fonts, table)
    if table.tab == "rules":
        rules_page.draw_rules(screen, rules, table.scroll)
    else:
        draw_top(screen, fonts, table)
        town.draw_town(screen, table.plots, fading_plot(table))
        draw_buttons(screen, fonts, table)
        draw_counts(screen, fonts, table)
        draw_messages(screen, fonts, table)
    pygame.display.flip()


def main():
    pygame.init()
    screen = pygame.display.set_mode(config.WINDOW_SIZE)
    pygame.display.set_caption("Civilization Dice Game")
    fonts = {
        "text": pygame.font.Font(None, config.TEXT_SIZE),
        "heading": pygame.font.Font(None, config.HEADING_SIZE),
    }
    rules = rules_page.make_page(fonts)
    clock = pygame.time.Clock()

    table = Table(game.new_game())
    start_turn(table)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == pygame.BUTTON_LEFT:
                handle_click(table, event.pos)
            elif event.type == pygame.MOUSEWHEEL and table.tab == "rules":
                scroll = table.scroll - event.y * config.SCROLL_SPEED
                table.scroll = rules_page.limit_scroll(rules, scroll)

        draw(screen, fonts, rules, table)
        seconds = clock.tick(config.FRAMES_PER_SECOND) / 1000
        if table.step == "ending" and table.tab == "game":
            pass_time(table, seconds)

    pygame.quit()


if __name__ == "__main__":
    main()
