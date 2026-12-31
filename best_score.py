"""Remembers the best score between games by keeping it in a small text file."""

from pathlib import Path

import config

SCORE_FILE = Path(__file__).parent / config.BEST_SCORE_FILE


def load_best():
    """Return the best score so far, or 0 if there isn't one we can read."""
    try:
        return int(SCORE_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        return 0


def save_if_best(years):
    """Save the score if it beats the best one. Return True if it did."""
    if years <= load_best():
        return False
    SCORE_FILE.write_text(f"{years}\n", encoding="utf-8")
    return True
