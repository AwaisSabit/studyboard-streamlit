"""Chart-ready data preparation, kept separate from rendering."""
from __future__ import annotations

from datetime import date, timedelta

from .goals import week_bounds


def minutes_by_subject(board, reference: date):
    """Planned and completed minutes per active subject for one week."""
    monday, sunday = week_bounds(reference)
    rows = []
    for subject in board.active_subjects():
        sessions = [s for s in board.sessions if s.subject_id == subject.id
                    and monday <= s.scheduled_on <= sunday]
        rows.append({
            "subject": subject.name,
            "planned_minutes": sum(s.planned_minutes for s in sessions),
            "completed_minutes": sum(s.actual_minutes for s in sessions if s.status == "completed"),
        })
    return rows


def minutes_by_day(board, reference: date):
    """Completed minutes for each day of the week containing ``reference``."""
    monday, _ = week_bounds(reference)
    active = board.active_subject_ids()
    rows = []
    for offset in range(7):
        day = monday + timedelta(days=offset)
        minutes = sum(s.actual_minutes for s in board.sessions
                      if s.scheduled_on == day and s.status == "completed"
                      and s.subject_id in active)
        rows.append({"date": day.isoformat(), "weekday": day.strftime("%a"),
                     "completed_minutes": minutes})
    return rows


def completion_by_subject(board):
    """All-time completion counts per active subject."""
    rows = []
    for subject in board.active_subjects():
        sessions = [s for s in board.sessions if s.subject_id == subject.id]
        completed = sum(1 for s in sessions if s.status == "completed")
        rows.append({
            "subject": subject.name, "sessions": len(sessions), "completed": completed,
            "completion_rate": round(100 * completed / len(sessions), 1) if sessions else None,
        })
    return rows


def confidence_by_subject(board):
    from .mastery import all_subject_mastery
    return [{"subject": row["name"], "average_confidence": row["average_confidence"]}
            for row in all_subject_mastery(board)]
