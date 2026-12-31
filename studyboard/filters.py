"""Filtering helpers shared by the interface and tests."""
from __future__ import annotations


def filter_sessions(sessions, subject_ids=None, statuses=None,
                    date_from=None, date_to=None, query=""):
    rows = list(sessions)
    if subject_ids:
        rows = [s for s in rows if s.subject_id in set(subject_ids)]
    if statuses:
        rows = [s for s in rows if s.status in set(statuses)]
    if date_from is not None:
        rows = [s for s in rows if s.scheduled_on >= date_from]
    if date_to is not None:
        rows = [s for s in rows if s.scheduled_on <= date_to]
    needle = str(query).strip().lower()
    if needle:
        rows = [s for s in rows
                if needle in s.title.lower() or needle in s.topic.lower()
                or needle in s.notes.lower()]
    return sorted(rows, key=lambda s: (s.scheduled_on, s.start_minute))
