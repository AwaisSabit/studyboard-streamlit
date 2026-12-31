"""Session planning: overlap checks and finding free slots."""
from __future__ import annotations

from datetime import date

from .models import Session


def sessions_overlap(first: Session, second: Session) -> bool:
    if first.scheduled_on != second.scheduled_on:
        return False
    return first.start_minute < second.end_minute and second.start_minute < first.end_minute


def find_conflicts(candidate: Session, sessions, ignore_id=None):
    """Planned or completed sessions clashing with ``candidate``.

    Skipped sessions free their slot, so they never conflict.
    """
    conflicts = []
    for other in sessions:
        if other.id == candidate.id or other.id == ignore_id:
            continue
        if other.status == "skipped":
            continue
        if sessions_overlap(candidate, other):
            conflicts.append(other)
    return sorted(conflicts, key=lambda s: s.start_minute)


def plan_session(board, subject_id, title, scheduled_on, start_minute=540,
                 planned_minutes=60, topic="", allow_conflict=False):
    if board.subject_by_id(subject_id) is None:
        raise ValueError("subject not found")
    if board.subject_by_id(subject_id).archived:
        raise ValueError("cannot plan sessions for an archived subject")
    number = len(board.sessions) + 1
    existing = {s.id for s in board.sessions}
    while f"session-{number}" in existing:
        number += 1
    candidate = Session(f"session-{number}", subject_id, title, scheduled_on,
                        start_minute=start_minute, planned_minutes=planned_minutes, topic=topic)
    conflicts = find_conflicts(candidate, board.sessions)
    if conflicts and not allow_conflict:
        names = ", ".join(c.title for c in conflicts)
        raise ValueError(f"time clashes with: {names}")
    board.sessions.append(candidate)
    return candidate


def complete_session(board, session_id, actual_minutes=None, confidence=None):
    for session in board.sessions:
        if session.id == session_id:
            session.status = "completed"
            session.actual_minutes = actual_minutes if actual_minutes is not None else session.planned_minutes
            if confidence is not None:
                if not 1 <= confidence <= 5:
                    raise ValueError("confidence must be between 1 and 5")
                session.confidence = confidence
            return session
    raise ValueError("session not found")


def suggest_next_slot(sessions, on: date, duration_minutes=60,
                      day_start=540, day_end=1260, step=15):
    """Earliest free start minute on ``on``, or None when the day is full."""
    if duration_minutes <= 0:
        raise ValueError("duration must be positive")
    busy = sorted(
        (s.start_minute, s.end_minute) for s in sessions
        if s.scheduled_on == on and s.status != "skipped"
    )
    start = day_start
    while start + duration_minutes <= day_end:
        end = start + duration_minutes
        if all(end <= busy_start or start >= busy_end for busy_start, busy_end in busy):
            return start
        start += step
    return None


def sessions_on(sessions, on: date, active_subject_ids=None):
    rows = [s for s in sessions if s.scheduled_on == on]
    if active_subject_ids is not None:
        rows = [s for s in rows if s.subject_id in active_subject_ids]
    return sorted(rows, key=lambda s: s.start_minute)
