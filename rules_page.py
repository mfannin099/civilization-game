"""Turns rules.md into one tall picture for the Rules tab."""

from pathlib import Path

import pygame

import config

RULES_FILE = Path(__file__).parent / "rules.md"


def split_items(chunk):
    """Join wrapped lines back together, giving one string per paragraph or list item."""
    items = []
    for line in chunk.splitlines():
        starts_item = line.startswith("- ") or line[0].isdigit()
        if starts_item or not items:
            items.append(line)
        else:
            items[-1] += " " + line.strip()
    return items


def wrap(font, text, width):
    """Split text into lines that fit in `width` pixels."""
    lines = [""]
    for word in text.split():
        longer = f"{lines[-1]} {word}".strip()
        if font.size(longer)[0] <= width:
            lines[-1] = longer
        else:
            lines.append(word)
    return lines


def table_rows(chunk):
    """Return a table's rows as lists of cells, without the |---| line."""
    rows = [[cell.strip() for cell in line.strip("|").split("|")] for line in chunk.splitlines()]
    return [rows[0], *rows[2:]]


def make_page(fonts):
    """Draw all of rules.md on one tall picture and return it."""
    width = config.RULES_SIZE[0]
    pieces = []  # (picture of some text, left, top)
    top = 0

    def add(font, text, color=config.TEXT_COLOR, left=0):
        pieces.append((font.render(text, True, color), left, top))

    rules = RULES_FILE.read_text(encoding="utf-8").replace("**", "").strip()
    for chunk in rules.split("\n\n"):
        if chunk.startswith("#"):
            add(fonts["heading"], chunk.lstrip("# "), config.RULES_HEADING_COLOR)
            top += config.LINE_HEIGHT

        elif chunk.startswith("|"):
            rows = table_rows(chunk)
            left = 0
            table_top = top
            for column in zip(*rows, strict=True):
                top = table_top
                for number, cell in enumerate(column):
                    color = config.RULES_HEADING_COLOR if number == 0 else config.TEXT_COLOR
                    add(fonts["text"], cell, color, left)
                    top += config.LINE_HEIGHT
                widest = max(fonts["text"].size(cell)[0] for cell in column)
                left += widest + config.RULES_COLUMN_GAP

        else:
            for item in split_items(chunk):
                for line in wrap(fonts["text"], item, width):
                    add(fonts["text"], line)
                    top += config.LINE_HEIGHT

        top += config.LINE_HEIGHT // 2

    page = pygame.Surface((width, top))
    page.fill(config.BACKGROUND_COLOR)
    for picture, left, piece_top in pieces:
        page.blit(picture, (left, piece_top))
    return page


def limit_scroll(page, scroll):
    """Keep `scroll` between the top and the bottom of the page."""
    lowest = max(0, page.get_height() - config.RULES_SIZE[1])
    return max(0, min(scroll, lowest))


def draw_rules(screen, page, scroll):
    """Show the part of the page we have scrolled to, with a scrollbar beside it."""
    left, top = config.RULES_POSITION
    width, height = config.RULES_SIZE
    screen.blit(page, (left, top), pygame.Rect(0, scroll, width, height))

    if page.get_height() > height:
        shown = height / page.get_height()
        bar_top = top + scroll * shown
        bar = pygame.Rect(left + width + 10, bar_top, 6, height * shown)
        pygame.draw.rect(screen, config.SCROLLBAR_COLOR, bar)
