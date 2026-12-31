from datetime import date

import pytest

from studyboard.models import ReviewTopic
from studyboard.revision import due_date, due_reviews, record_review, upcoming_reviews
from studyboard.seed import build_seed_board

REF = date(2026, 12, 31)


def test_due_date_adds_interval():
    review = ReviewTopic("r", "maths", "Fractions", date(2026, 12, 28), interval_days=3)
    assert due_date(review) == date(2026, 12, 31)


def test_seed_due_reviews_exclude_archived_subject():
    board = build_seed_board(REF)
    due = due_reviews(board.reviews, REF, board.active_subject_ids())
    topics = [r.topic for r in due]
    assert "Map symbols" not in topics
    assert topics[0] == "Fractions"  # due 2026-12-28, most overdue


def test_upcoming_reviews_within_window():
    board = build_seed_board(REF)
    upcoming = upcoming_reviews(board.reviews, REF, days=14, active_subject_ids=board.active_subject_ids())
    assert [r.topic for r in upcoming] == ["Python functions"]


def test_good_recall_grows_interval():
    review = ReviewTopic("r", "maths", "Fractions", date(2026, 12, 1),
                         interval_days=6, repetitions=2, ease_factor=2.5)
    record_review(review, 5, date(2026, 12, 7))
    assert review.repetitions == 3
    assert review.interval_days == 15
    assert review.ease_factor > 2.5


def test_poor_recall_resets_interval():
    review = ReviewTopic("r", "maths", "Fractions", date(2026, 12, 1),
                         interval_days=14, repetitions=4)
    record_review(review, 1, date(2026, 12, 15))
    assert review.repetitions == 0
    assert review.interval_days == 1


def test_quality_must_be_in_range():
    review = ReviewTopic("r", "maths", "Fractions", date(2026, 12, 1))
    with pytest.raises(ValueError):
        record_review(review, 6, date(2026, 12, 2))
