# Civilization Dice Game

A small single-player dice game in Python. Roll dice, collect resources, feed
your people and build. You have 15 turns to build a civilization that lasts as
many years as it can.

The game is being built one version at a time. See [rules.md](rules.md) for the
full rules and `CLAUDE.md` for the version plan.

## Setup

Install [uv](https://docs.astral.sh/uv/), which manages Python and the project's
packages:

```bash
brew install uv
```

## Play

In a window:

```bash
uv run play_pygame.py
```

In the terminal:

```bash
uv run play_text.py
```

## Test

```bash
uv run pytest
```
