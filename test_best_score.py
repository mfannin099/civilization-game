"""Tests for best_score.py. They use a temporary file, never your real record."""

import pytest

import best_score


@pytest.fixture(autouse=True)
def score_file(tmp_path, monkeypatch):
    """Point best_score at an empty temporary folder for every test."""
    path = tmp_path / "best_score.txt"
    monkeypatch.setattr(best_score, "SCORE_FILE", path)
    return path


def test_no_record_yet():
    assert best_score.load_best() == 0


def test_first_score_is_saved():
    assert best_score.save_if_best(40)
    assert best_score.load_best() == 40


def test_only_a_higher_score_replaces_the_best():
    best_score.save_if_best(40)
    assert not best_score.save_if_best(39)
    assert not best_score.save_if_best(40)
    assert best_score.load_best() == 40
    assert best_score.save_if_best(41)
    assert best_score.load_best() == 41


def test_zero_years_is_not_a_record(score_file):
    assert not best_score.save_if_best(0)
    assert not score_file.exists()


@pytest.mark.parametrize("damaged", [b"", b"lots", b"4.5", b"\xff\xfe\x00"])
def test_damaged_file_counts_as_no_record(score_file, damaged):
    score_file.write_bytes(damaged)
    assert best_score.load_best() == 0
    assert best_score.save_if_best(10)
    assert best_score.load_best() == 10
