"""Weekly goal progress, always scoped to one Monday-to-Sunday week."""
from __future__ import annotations

from datetime import date, timedelta

from .seed import week_start


def week_bounds(reference: date):
    monday = week_start(reference)
    return monday, monday + timedelta(days=6)


def weekly_progress(sessions, goal, reference: date, active_subject_ids=None):
    """Progress toward ``goal`` for the week containing ``reference``.

    Planned, completed and remaining minutes all come from the same week
    and the same subject scope, so the numbers reconcile. When nothing has
    been planned or completed yet the status is "unknown", not "behind".
    """
    monday, sunday = week_bounds(reference)
    rows = []
    for session in sessions:
        if not monday <= session.scheduled_on <= sunday:
            continue
        if active_subject_ids is not None and session.subject_id not in active_subject_ids:
            continue
        if goal is not None and goal.subject_id and session.subject_id != goal.subject_id:
            continue
        rows.append(session)
    target = goal.weekly_minutes if goal is not None else 0
    completed_minutes = sum(s.actual_minutes for s in rows if s.status == "completed")
    planned_minutes = sum(s.planned_minutes for s in rows)
    remaining_minutes = max(target - completed_minutes, 0) if target else 0
    percent = round(100 * completed_minutes / target, 1) if target else None
    if not rows:
        status = "unknown"
    elif target and completed_minutes >= target:
        status = "achieved"
    elif percent is not None and percent >= 50:
        status = "on track"
    else:
        status = "in progress"
    return {
        "week_start": monday, "week_end": sunday, "target_minutes": target,
        "planned_minutes": planned_minutes, "completed_minutes": completed_minutes,
        "remaining_minutes": remaining_minutes, "percent": percent, "status": status,
        "session_count": len(rows),
    }


def subject_targets(board, reference: date):
    """Per-subject weekly target progress for active subjects only."""
    monday, sunday = week_bounds(reference)
    rows = []
    for subject in board.active_subjects():
        sessions = [s for s in board.sessions if s.subject_id == subject.id
                    and monday <= s.scheduled_on <= sunday]
        completed = sum(s.actual_minutes for s in sessions if s.status == "completed")
        rows.append({
            "subject_id": subject.id, "name": subject.name,
            "target_minutes": subject.weekly_target_minutes,
            "completed_minutes": completed,
            "planned_minutes": sum(s.planned_minutes for s in sessions),
            "percent": round(100 * completed / subject.weekly_target_minutes, 1)
                       if subject.weekly_target_minutes else None,
        })
    return rows
