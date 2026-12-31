import pytest

from studyboard.seed import build_seed_board
from studyboard.subjects import (
    add_subject, rename_subject, set_archived, slugify, subject_session_counts,
)
from datetime import date

REF = date(2026, 12, 31)


def test_slugify_cleans_names():
    assert slugify("Computer Science!") == "computer-science"
    assert slugify("   ") == "subject"


def test_add_subject_creates_unique_id():
    board = build_seed_board(REF)
    subject = add_subject(board, "Chemistry")
    assert subject.id == "chemistry"
    assert subject in board.active_subjects()


def test_add_subject_rejects_duplicate_active_name():
    board = build_seed_board(REF)
    with pytest.raises(ValueError):
        add_subject(board, "mathematics")


def test_add_subject_allows_name_of_archived_subject():
    board = build_seed_board(REF)
    subject = add_subject(board, "Geography")
    assert subject.id == "geography-2"


def test_rename_subject_and_duplicate_guard():
    board = build_seed_board(REF)
    assert rename_subject(board, "maths", "Pure Mathematics").name == "Pure Mathematics"
    with pytest.raises(ValueError):
        rename_subject(board, "maths", "Physics")
    with pytest.raises(ValueError):
        rename_subject(board, "missing", "Anything")


def test_archive_and_restore_subject():
    board = build_seed_board(REF)
    set_archived(board, "maths", True)
    assert "maths" not in board.active_subject_ids()
    set_archived(board, "maths", False)
    assert "maths" in board.active_subject_ids()


def test_session_counts_skip_archived_by_default():
    board = build_seed_board(REF)
    counts = subject_session_counts(board)
    assert "geography" not in counts
    assert counts["maths"] > 0
    assert subject_session_counts(board, include_archived=True)["geography"] == 2
