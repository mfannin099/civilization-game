"""Play the game in a window. Run with: uv run play_pygame.py"""

from dataclasses import dataclass, field

import pygame

import config
import game
from play_text import describe

# The question to show at each step of a turn.
PROMPTS = {
    "roll": "Time to roll",
    "pick": "Pick a resource",
    "build": "Build something?",
    "over": "Game over",
}


def empty_board():
    """Return a list of plots with nothing built on them."""
    return [None] * (config.BOARD_COLUMNS * config.BOARD_ROWS)


@dataclass
class Table:
    """The game, plus what the window has to remember between clicks."""

    state: game.GameState
    step: str = "roll"
    plots: list = field(default_factory=empty_board)
    messages: list = field(default_factory=list)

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
        lost = short * config.POINTS_LOST_PER_UNPAID_FOOD
        table.messages.append(
            f"Your people need {needed} food. You're {short} short: -{lost} to your score"
        )
        only = ", ".join(config.HUNGRY_CAN_BUILD)
        table.messages.append(f"While they're hungry, you can only build: {only}")
    else:
        table.messages.append(f"Your people eat {needed} food")


def build(table, building):
    """Build something and put it on the board."""
    game.build(table.player, building)
    table.messages.append(f"You built a {building}.")
    update_plots(table)


def end_turn(table):
    """Start the next turn, or show the score if that was the last one."""
    game.end_turn(table.state)
    if game.is_over(table.state):
        table.step = "over"
        table.messages = score_lines(table.player)
    else:
        start_turn(table)


def score_lines(player):
    """Return where the player's points came from, then the total."""
    return [
        f"Points from buildings: {game.building_points(player)}",
        f"Points from science: {game.science_points(player)}",
        f"Points lost to hunger: {game.hunger_points(player)}",
        f"Final score: {game.final_score(player)}",
    ]


def update_plots(table):
    """Make the board match what the player owns.

    A full board stops filling up, but the list below it still counts everything.
    """
    plots = table.plots
    for name, count in table.player.buildings.items():
        while plots.count(name) > count:
            plots[plots.index(name)] = None
        while plots.count(name) < count and None in plots:
            plots[plots.index(None)] = name


# Buttons


def get_choices(table):
    """Return what the player can click at this step."""
    if table.step == "roll":
        return ["roll the dice"]
    if table.step == "pick":
        return config.RESOURCES
    if table.step == "build":
        return [*game.available_buildings(table.player), "end turn"]
    return []


def make_choice(table, choice):
    """Do what the clicked button says."""
    if table.step == "roll":
        roll(table)
    elif table.step == "pick":
        collect(table, choice)
    elif choice == "end turn":
        end_turn(table)
    else:
        build(table, choice)


def button_rect(index):
    """Return where a button goes. The first one is at the top."""
    left, top = config.BUTTONS_POSITION
    width, height = config.BUTTON_SIZE
    return pygame.Rect(left, top + index * (height + config.BUTTON_GAP), width, height)


def clicked_choice(table, position):
    """Return the choice whose button is at `position`, or None."""
    for index, choice in enumerate(get_choices(table)):
        if button_rect(index).collidepoint(position):
            return choice
    return None


# Drawing


def draw_text(screen, font, text, position):
    """Draw one line of text with its top left corner at `position`."""
    screen.blit(font.render(text, True, config.TEXT_COLOR), position)


def draw_top(screen, fonts, table):
    """Draw the turn number and the player's resources."""
    turn = min(table.state.turn, config.TOTAL_TURNS)
    heading = f"Turn {turn} of {config.TOTAL_TURNS}"
    draw_text(screen, fonts["heading"], heading, config.TURN_POSITION)

    left, top = config.RESOURCES_POSITION
    for name, amount in table.player.resources.items():
        draw_text(screen, fonts["text"], f"{name}: {amount}", (left, top))
        left += config.RESOURCE_WIDTH


def draw_board(screen, fonts, table):
    """Draw every plot, with a building's color and name if it has one."""
    left, top = config.BOARD_POSITION
    step = config.PLOT_SIZE + config.PLOT_GAP
    for index, building in enumerate(table.plots):
        row, column = divmod(index, config.BOARD_COLUMNS)
        plot = pygame.Rect(
            left + column * step, top + row * step, config.PLOT_SIZE, config.PLOT_SIZE
        )
        if building is None:
            pygame.draw.rect(screen, config.EMPTY_PLOT_COLOR, plot)
        else:
            pygame.draw.rect(screen, config.BUILDINGS[building]["color"], plot)
            for line, word in enumerate(building.split()):
                position = (plot.x + 5, plot.y + 5 + line * config.PLOT_TEXT_SIZE)
                draw_text(screen, fonts["plot"], word, position)


def draw_buttons(screen, fonts, table):
    """Draw the question for this step and a button for each answer."""
    draw_text(screen, fonts["text"], PROMPTS[table.step], config.PROMPT_POSITION)
    for index, choice in enumerate(get_choices(table)):
        rect = button_rect(index)
        label = choice.capitalize()
        if choice in config.BUILDINGS:
            label += f": {describe(config.BUILDINGS[choice]['cost'])}"
        pygame.draw.rect(screen, config.BUTTON_COLOR, rect)
        draw_text(screen, fonts["text"], label, (rect.x + 10, rect.y + 10))


def draw_messages(screen, fonts, table):
    """Draw what the player owns, then the latest messages."""
    owned = [f"{name} x{count}" for name, count in table.player.buildings.items() if count > 0]
    if owned:
        text = f"Buildings: {', '.join(owned)}"
        draw_text(screen, fonts["text"], text, config.BUILDINGS_POSITION)

    left, top = config.MESSAGES_POSITION
    for message in table.messages[-config.MESSAGES_SHOWN :]:
        draw_text(screen, fonts["text"], message, (left, top))
        top += config.LINE_HEIGHT


def draw(screen, fonts, table):
    """Draw the whole window, then show it."""
    screen.fill(config.BACKGROUND_COLOR)
    draw_top(screen, fonts, table)
    draw_board(screen, fonts, table)
    draw_buttons(screen, fonts, table)
    draw_messages(screen, fonts, table)
    pygame.display.flip()


def main():
    pygame.init()
    screen = pygame.display.set_mode(config.WINDOW_SIZE)
    pygame.display.set_caption("Civilization Dice Game")
    fonts = {
        "text": pygame.font.Font(None, config.TEXT_SIZE),
        "heading": pygame.font.Font(None, config.HEADING_SIZE),
        "plot": pygame.font.Font(None, config.PLOT_TEXT_SIZE),
    }
    clock = pygame.time.Clock()

    table = Table(game.new_game())
    start_turn(table)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == pygame.BUTTON_LEFT:
                choice = clicked_choice(table, event.pos)
                if choice is not None:
                    make_choice(table, choice)

        draw(screen, fonts, table)
        clock.tick(config.FRAMES_PER_SECOND)

    pygame.quit()


if __name__ == "__main__":
    main()
