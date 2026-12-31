# Civilization Dice Game

A small civilization-style dice game in Python. The owner knows Python well,
but game development and pygame are new to them. Learning matters as much as
the finished game, so teach as you go.

## How to work with me

- Build one version at a time. Stop after each one and wait for my go-ahead.
- Before coding, tell me briefly what you'll add and why.
- Afterward, walk me through the code, explain any new concept, and tell me how
  to run it.
- End each version with one small change I can try myself.
- Keep the code simple and readable. Don't add features I didn't ask for.
- Do all work on a branch, never directly on main. Start a new branch for each
  version or change, named `branch-name-MM-DD-YYYY` using today's date, e.g.
  `roll-dice-01-02-2027`.
- Ask before you create a GitHub repo, push, or merge.

## The game

The full rules are in `rules.md`, loaded here: @rules.md

Keep the numbers easy to change: they all live in `config.py`. When a number
changes, update `rules.md` and `config.py` together. When a rule changes, update
`rules.md` and `game.py` together.

## The ending

The goal is a civilization that lasts. The score is how many years it stands
after the last turn, not points.

- Buildings fall one at a time, shortest-lived first. Each one adds its own years.
- Each building's years are rolled at random from a range, like 1 to 2 for a farm
  or 5 to 7 for a hall.
- Leftover food and science levels add years. Going hungry takes years away.
- Storms, earthquakes and wars still strike in those years. Each one destroys
  buildings, along with the years they had left.
- The window shows the years passing while the town fades back to grass, one
  building at a time.

## Planned: bots

The game is single player for now. Later it will most likely be one person
against 1 to 3 bots (simulated players), so keep that easy to add:

- `Player` holds what one player owns. `GameState` holds what everyone shares.
- Loop over `state.players`, even while there is only one.
- `game.py` never asks who is choosing. It takes the choice as an argument, so a
  person or a bot can make it.

Don't build the bots until I ask.

## Versions

1. Roll 2 dice and print the resource their total pays.
2. Play 15 turns with resources that add up, including choosing what "any"
   becomes.
3. Add buildings, with costs and effects stored as data. Show the points they are
   worth at the end. Setbacks (famine, storm, earthquake) and science tiers come
   right after this version.
4. Add feeding and the final score, with pytest tests. This is the first complete
   game, played in the terminal.
5. Teach me pygame basics in a separate practice file: a window, a shape and a
   click.
6. Build the pygame version of the game, reusing the same rules.
7. Score by how many years the civilization lasts, and show the town fading away.
8. Extras we choose together, such as good events, a map, or bots to test
   balance.

## Structure

- `rules.md`: the rules in plain English, for players.
- `config.py`: every number and table you can change. No logic here.
- `game.py`: rules only. No pygame, print or input here. Use settings as
  `config.NAME`.
- `play_text.py`: terminal version.
- `play_pygame.py`: visual version, added in version 6. Its sizes and colors are in
  `config.py`.
- `town.py`: draws the 3D town for `play_pygame.py`. Each building's shape is in
  `BUILDING_SHAPES` in `config.py`.
- `dice_art.py`: draws the dice for `play_pygame.py`, including the tumbling.
- `rules_page.py`: draws the Rules tab from `rules.md`. It understands headings,
  paragraphs, lists and tables.
- `best_score.py`: saves the best score in `best_score.txt`, which stays off GitHub.
  Tests are in `test_best_score.py`.
- `test_game.py`: tests for the rules. Run them with `uv run pytest`. Read numbers
  from `config.py`, so changing a price doesn't break a test.

## Setup

- GitHub repo: https://github.com/mfannin099/civilization-game
- Use uv, not `python -m venv` or pip. Run files with `uv run play_text.py` and
  add packages with `uv add <package>`.
