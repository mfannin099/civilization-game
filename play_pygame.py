"""Play the game in a window. Run with: uv run play_pygame.py"""

from dataclasses import dataclass, field

import pygame

import best_score
import config
import dice_art
import game
import rules_page
import town
from play_text import describe, describe_event, describe_fallen

# What the big button says at each step, and the steps where you can click it.
# It's hidden while the years go by, because there's nothing to press.
MAIN_BUTTON_TEXT = {
    "roll": "Roll the dice",
    "rolling": "Rolling...",
    "pick": "Pick a resource",
    "build": "End turn",
    "over": "Start over",
}
MAIN_BUTTON_STEPS = ["roll", "build", "over"]

# The question above the list of choices, at the steps that have one.
QUESTIONS = {"pick": "Pick a resource", "build": "Build something?"}


@dataclass
class Card:
    """An announcement on top of the town."""

    title: str
    text: str
    kind: str  # "bad", "good" or "calm", which picks its colors
    seconds: float | None = config.CARD_SECONDS  # None means it waits for OK


def empty_plots():
    """Return a list with nothing built on any of the town's tiles."""
    return [None] * (config.TOWN_COLUMNS * config.TOWN_ROWS)


@dataclass
class Table:
    """The game, plus what the window has to remember between clicks."""

    state: game.GameState
    step: str = "roll"
    plots: list = field(default_factory=empty_plots)
    dice: list = field(default_factory=list)
    lines: list = field(default_factory=list)  # (style, text) for each line in the tray
    cards: list = field(default_factory=list)  # the first one is showing
    wait: float = 0  # seconds until the buttons work again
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

    @property
    def is_blocked(self):
        """True while a card is waiting for OK."""
        return bool(self.cards) and self.cards[0].seconds is None


# Playing a turn


def start_turn(table):
    """Clear the tray, then see if a setback happens."""
    table.step = "roll"
    table.dice = []
    table.lines = [("big", "Ready to roll")]
    table.cards = []
    setback = game.roll_setback()
    if setback:
        title = f"{setback.capitalize()}!"
        for player in table.state.players:
            lost = game.apply_setback(player, setback)
            if lost:
                table.cards.append(Card(title, f"You lose {describe(lost)}", "bad", seconds=None))
            else:
                table.cards.append(Card(title, "You lose nothing", "calm"))
        update_plots(table)


def roll(table):
    """Decide the roll now, then let the dice tumble before showing it."""
    table.step = "rolling"
    table.dice = game.roll_dice(config.DICE_PER_ROLL)
    table.lines = []
    table.wait = config.ROLL_SECONDS


def land(table):
    """Collect what the dice pay, or ask which resource to take."""
    resource = game.resource_for_roll(table.dice)
    if resource == "any":
        table.step = "pick"
        table.lines = [("big", "Pick anything!")]
    else:
        collect(table, resource)


def collect(table, resource):
    """Take what the roll and the buildings give, then feed everyone."""
    player = table.player
    old_tiers = game.reached_tiers(player)

    amount = game.collect_roll(player, resource)
    table.lines = [("big", f"+{amount} {resource}")]
    bonuses = game.collect_bonuses(player)
    if bonuses:
        table.lines.append(("quiet", "Your buildings made"))
        table.lines.append(("normal", describe(bonuses)))
    for level in game.reached_tiers(player):
        if level not in old_tiers:
            text = config.SCIENCE_TIERS[level]["text"]
            table.cards.append(Card(f"Science {level}!", text, "good"))

    feed(table)
    table.step = "build"


def feed(table):
    """Feed the player's people and say if anyone went hungry."""
    needed = game.food_needed(table.player)
    short = game.feed(table.player)
    if short:
        lost = short * config.YEARS_LOST_PER_UNPAID_FOOD
        only = ", ".join(config.HUNGRY_CAN_BUILD)
        table.lines += [
            ("warning", f"Hungry! They need {needed} food, {short} short"),
            ("warning", f"-{lost} to your score. You can only build: {only}"),
        ]
    else:
        table.lines.append(("quiet", f"Your people ate {needed} food"))


def build(table, building):
    """Build something and put it in the town."""
    turns_before = table.player.extra_turns
    game.build(table.player, building)
    if table.player.extra_turns > turns_before:
        table.cards.append(Card("Extra turn!", f"Your {building} makes the game longer", "good"))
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
    table.dice = []
    table.cards = []
    table.lines = [("big", "The years go by...")]
    if extra > 0:
        text = f"Years before anything fades, from food and science: {extra}"
        table.lines.append(("normal", text))
    elif extra < 0:
        table.lines.append(("warning", f"Years lost to hunger: {-extra}"))


def pass_time(table, seconds):
    """Move everything that changes by itself: the dice, the cards and the years."""
    table.wait = max(0, table.wait - seconds)
    if table.step == "rolling" and table.wait == 0:
        land(table)

    if table.cards and not table.is_blocked:
        table.cards[0].seconds -= seconds
        if table.cards[0].seconds <= 0:
            table.cards.pop(0)
    elif table.step == "ending":
        pass_years(table, seconds)


def pass_years(table, seconds):
    """Move the years on, and take away any buildings whose time has come."""
    table.year += seconds * config.YEARS_PER_SECOND
    while table.events and table.year >= table.events[0].year:
        event = table.events.pop(0)
        table.lines = [("big", "The years go by..."), ("normal", describe_event(event))]
        for building in event.fallen:
            game.lose_building(table.player, building.name)
            if building in table.fall_plots:
                table.plots[table.fall_plots[building]] = None
        if event.cause != "age":
            # Stop here, so the years wait until this card has gone.
            title = f"{event.cause.capitalize()}!"
            table.cards.append(Card(title, f"You lose {describe_fallen(event)}", "bad"))
            table.year = event.year
            return

    if not table.events and table.year >= table.ending.lasted:
        table.step = "over"
        table.best = best_score.load_best()
        table.lines = score_lines(table)


def start_over(table):
    """Begin a new game with an empty town."""
    table.state = game.new_game()
    table.plots = empty_plots()
    start_turn(table)


def result_lines(table):
    """Return the tray's lines for how long the civilization lasted."""
    lasted = table.ending.lasted
    return [
        ("quiet", "Your civilization lasted"),
        ("big", f"{lasted} year" if lasted == 1 else f"{lasted} years"),
        ("good", "NEW BEST!") if table.is_new_best else ("quiet", f"Your best: {table.best}"),
    ]


def score_lines(table):
    """Return the tray's lines for where those years came from."""
    player = table.player
    return [
        ("normal", f"Years from buildings: {table.ending.building_years}"),
        ("normal", f"Years from science: {game.science_years(player)}"),
        ("normal", f"Years from stored food: {game.food_years(player)}"),
        ("normal", f"Years lost to hunger: {game.hunger_years(player)}"),
        ("normal", f"Years lost to setbacks: {table.ending.setback_years}"),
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
    """Return the list of things to pick from at this step."""
    if table.step == "pick":
        return config.RESOURCES
    if table.step == "build":
        return game.available_buildings(table.player)
    return []


def make_choice(table, choice):
    """Take the resource or build the building that was clicked."""
    if table.step == "pick":
        collect(table, choice)
    else:
        build(table, choice)


def press_main_button(table):
    """Move the game along."""
    table.wait = config.REST_SECONDS
    if table.step == "roll":
        roll(table)
    elif table.step == "build":
        end_turn(table)
    elif table.step == "over":
        start_over(table)


def choice_rect(index):
    """Return where a choice's button goes. The first one is at the top."""
    left, top = config.BUTTONS_POSITION
    width, height = config.BUTTON_SIZE
    return pygame.Rect(left, top + index * (height + config.BUTTON_GAP), width, height)


def main_button_rect():
    """Return where the big button goes."""
    return pygame.Rect(config.MAIN_BUTTON_POSITION, config.MAIN_BUTTON_SIZE)


def main_button_works(table):
    """Return True if clicking the big button would do something."""
    return table.step in MAIN_BUTTON_STEPS and table.wait == 0


def card_rect(card):
    """Return where a card goes, centered over the town."""
    waits = card.seconds is None
    size = config.CARD_SIZE if waits else config.SMALL_CARD_SIZE
    rect = pygame.Rect((0, 0), size)
    rect.centerx = config.TOWN_POSITION[0] + config.TOWN_SIZE[0] // 2
    rect.top = config.CARD_TOP if waits else config.SMALL_CARD_TOP
    return rect


def ok_rect(card):
    """Return where a card's OK button goes."""
    rect = pygame.Rect((0, 0), config.OK_BUTTON_SIZE)
    rect.midbottom = card_rect(card).midbottom
    return rect.move(0, -20)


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

    if table.tab != "game":
        return
    if table.is_blocked:
        if ok_rect(table.cards[0]).collidepoint(position):
            table.cards.pop(0)
        return
    if main_button_works(table) and main_button_rect().collidepoint(position):
        press_main_button(table)
        return
    for index, choice in enumerate(get_choices(table)):
        if table.wait == 0 and choice_rect(index).collidepoint(position):
            make_choice(table, choice)
            return


# Drawing


def draw_text(screen, font, text, position, color=config.TEXT_COLOR):
    """Draw one line of text with its top left corner at `position`."""
    screen.blit(font.render(text, True, color), position)


def draw_centered(screen, font, text, center, color):
    """Draw one line of text with its middle at `center`."""
    picture = font.render(text, True, color)
    screen.blit(picture, picture.get_rect(center=center))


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
    """Draw the big button, then a button for each thing to pick from."""
    if table.step in MAIN_BUTTON_TEXT:
        color, text_color = config.RESTING_BUTTON_COLOR, config.RESTING_BUTTON_TEXT_COLOR
        if main_button_works(table):
            color, text_color = config.MAIN_BUTTON_COLOR, config.MAIN_BUTTON_TEXT_COLOR
        rect = main_button_rect()
        pygame.draw.rect(screen, color, rect, border_radius=12)
        label = MAIN_BUTTON_TEXT[table.step]
        draw_centered(screen, fonts["heading"], label, rect.center, text_color)

    draw_text(screen, fonts["text"], QUESTIONS.get(table.step, ""), config.PROMPT_POSITION)
    for index, choice in enumerate(get_choices(table)):
        rect = choice_rect(index)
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


def draw_lines(screen, fonts, lines, left):
    """Draw lines of text down the tray, each in its own style."""
    top = config.TRAY_TEXT_TOP
    for style_name, text in lines:
        style = config.LINE_STYLES[style_name]
        draw_text(screen, fonts[style["font"]], text, (left, top), style["color"])
        top += style["height"]


def draw_tray(screen, fonts, table):
    """Draw the tray: dice during the game, then the years and the score."""
    rect = (config.TRAY_POSITION, config.TRAY_SIZE)
    pygame.draw.rect(screen, config.TRAY_COLOR, rect, border_radius=12)
    if table.step == "ending":
        draw_lines(screen, fonts, table.lines, config.TRAY_LEFT)
        return
    if table.step == "over":
        draw_lines(screen, fonts, result_lines(table), config.TRAY_LEFT)
    else:
        dice_art.draw_dice(screen, table.dice, table.wait if table.step == "rolling" else 0)
    draw_lines(screen, fonts, table.lines, config.TRAY_RIGHT)


def draw_card(screen, fonts, card):
    """Draw a card. One that waits for OK also makes everything behind it darker."""
    rect = card_rect(card)
    colors = config.CARD_COLORS[card.kind]
    if card.seconds is None:
        shadow = pygame.Surface(config.WINDOW_SIZE, pygame.SRCALPHA)
        shadow.fill((0, 0, 0, config.DIMMED))
        screen.blit(shadow, (0, 0))

    # Draw it on its own picture first, so the whole card can fade at once.
    picture = pygame.Surface(rect.size, pygame.SRCALPHA)
    whole = picture.get_rect()
    pygame.draw.rect(picture, colors["back"], whole, border_radius=14)
    pygame.draw.rect(picture, colors["edge"], whole, width=3, border_radius=14)
    if card.seconds is None:
        draw_centered(picture, fonts["big"], card.title, (whole.centerx, 48), colors["text"])
        draw_centered(picture, fonts["heading"], card.text, (whole.centerx, 96), colors["text"])
        button = ok_rect(card).move(-rect.x, -rect.y)
        pygame.draw.rect(picture, colors["edge"], button, border_radius=10)
        draw_centered(picture, fonts["heading"], "OK", button.center, colors["back"])
    else:
        draw_centered(picture, fonts["heading"], card.title, (whole.centerx, 25), colors["text"])
        draw_centered(picture, fonts["text"], card.text, (whole.centerx, 53), colors["text"])
        picture.set_alpha(int(255 * min(1, card.seconds / config.CARD_FADE_SECONDS)))
    screen.blit(picture, rect)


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
        draw_tray(screen, fonts, table)
        if table.cards:
            draw_card(screen, fonts, table.cards[0])
    pygame.display.flip()


def main():
    pygame.init()
    screen = pygame.display.set_mode(config.WINDOW_SIZE)
    pygame.display.set_caption("Civilization Dice Game")
    fonts = {
        "text": pygame.font.Font(None, config.TEXT_SIZE),
        "heading": pygame.font.Font(None, config.HEADING_SIZE),
        "big": pygame.font.Font(None, config.BIG_TEXT_SIZE),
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
        if table.tab == "game":
            pass_time(table, seconds)

    pygame.quit()


if __name__ == "__main__":
    main()
