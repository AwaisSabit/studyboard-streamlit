"""Study streaks from completed session dates."""
from __future__ import annotations

from datetime import date, timedelta


def completed_dates(sessions, active_subject_ids=None):
    dates = set()
    for session in sessions:
        if session.status != "completed":
            continue
        if active_subject_ids is not None and session.subject_id not in active_subject_ids:
            continue
        dates.add(session.scheduled_on)
    return dates


def current_streak(sessions, today: date, active_subject_ids=None) -> int:
    """Consecutive study days ending today, or yesterday if today is pending.

    A day with nothing checked yet does not break the streak.
    """
    dates = completed_dates(sessions, active_subject_ids)
    if not dates:
        return 0
    cursor = today if today in dates else today - timedelta(days=1)
    if cursor not in dates:
        return 0
    streak = 0
    while cursor in dates:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def longest_streak(sessions, active_subject_ids=None) -> int:
    dates = sorted(completed_dates(sessions, active_subject_ids))
    best = run = 0
    previous = None
    for day in dates:
        run = run + 1 if previous is not None and day == previous + timedelta(days=1) else 1
        best = max(best, run)
        previous = day
    return best


def active_days_between(sessions, start: date, end: date, active_subject_ids=None) -> int:
    return sum(1 for day in completed_dates(sessions, active_subject_ids) if start <= day <= end)
