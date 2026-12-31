"""Spaced repetition scheduling for revision topics (SM-2 style)."""
from __future__ import annotations

from datetime import date, timedelta


def due_date(review) -> date:
    return review.last_reviewed_on + timedelta(days=review.interval_days)


def is_due(review, today: date) -> bool:
    return due_date(review) <= today


def due_reviews(reviews, today: date, active_subject_ids=None):
    """Due topics, most overdue first; archived subjects never appear."""
    rows = []
    for review in reviews:
        if active_subject_ids is not None and review.subject_id not in active_subject_ids:
            continue
        if is_due(review, today):
            rows.append(review)
    return sorted(rows, key=lambda r: due_date(r))


def upcoming_reviews(reviews, today: date, days=7, active_subject_ids=None):
    rows = []
    for review in reviews:
        if active_subject_ids is not None and review.subject_id not in active_subject_ids:
            continue
        if today < due_date(review) <= today + timedelta(days=days):
            rows.append(review)
    return sorted(rows, key=lambda r: due_date(r))


def record_review(review, quality: int, reviewed_on: date):
    """Update interval and ease from a 0-5 recall quality score."""
    if not 0 <= quality <= 5:
        raise ValueError("quality must be between 0 and 5")
    review.last_reviewed_on = reviewed_on
    if quality < 3:
        review.repetitions = 0
        review.interval_days = 1
    else:
        review.repetitions += 1
        if review.repetitions == 1:
            review.interval_days = 1
        elif review.repetitions == 2:
            review.interval_days = 6
        else:
            review.interval_days = max(1, round(review.interval_days * review.ease_factor))
    review.ease_factor = max(
        1.3, review.ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    )
    return review
