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
- Start a new branch for each version, named `branch-name-MM-DD-YYYY` using
  today's date, e.g. `roll-dice-01-02-2027`.
- Ask before you create a GitHub repo, push, or merge.

## The game

Single player, 15 turns, highest score wins. Start with 3 dice and 2 food.

Each turn:

1. Roll the dice. Faces: food, wood, stone, gold, science, any (my choice).
2. Reroll any dice I choose, once.
3. Collect the resources, plus any building bonuses.
4. Feed my people: pay 1 food, plus 1 per house. Lose 1 point for each food I
   can't pay.
5. Build anything I can afford.

Buildings:

| Building | Cost            | Effect                                     |
| -------- | --------------- | ------------------------------------------ |
| Farm     | 2 wood          | +1 food every turn                         |
| House    | 2 wood, 1 stone | +1 die, but +1 food to pay each turn       |
| Library  | 2 stone, 1 gold | +1 science every turn                      |
| Monument | 3 stone, 2 gold | 5 points                                   |

Science has no use until version 7. These numbers are first guesses, so keep
them easy to change.

## Versions

1. Roll 3 dice and print the resources.
2. Play 15 turns with resources that add up, including choosing what "any"
   becomes.
3. Add buildings, with costs and effects stored as data.
4. Add feeding, the reroll and the final score, with pytest tests. This is the
   first complete game, played in the terminal.
5. Teach me pygame basics in a separate practice file: a window, a shape and a
   click.
6. Build the pygame version of the game, reusing the same rules.
7. Extras we choose together, such as ages unlocked by science, random events, a
   map, or bots to test balance.

## Structure

- `game.py`: rules only. No pygame, print or input here.
- `play_text.py`: terminal version.
- `play_pygame.py`: visual version, added in version 6.
- `test_game.py`: tests, added in version 4.

## Setup

- GitHub repo: https://github.com/mfannin099/civilization-game
- Use uv, not `python -m venv` or pip. Run files with `uv run play_text.py` and
  add packages with `uv add <package>`.
