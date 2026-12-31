"""Dashboard headline metrics.

Every headline number uses the same scope: the Monday-to-Sunday week
containing the reference date, active subjects only. Archived subjects
never count. When nothing has been planned in the week, status reads
"unknown" rather than a degraded or behind label.
"""
from __future__ import annotations

from datetime import date

from .goals import weekly_progress
from .revision import due_reviews
from .streaks import current_streak, longest_streak


def dashboard_metrics(board, reference: date | None = None):
    today = reference or date.today()
    active_ids = board.active_subject_ids()
    goal = next((g for g in board.goals if g.active and g.subject_id is None), None)
    progress = weekly_progress(board.sessions, goal, today, active_ids)
    monday, sunday = progress["week_start"], progress["week_end"]
    week = [s for s in board.sessions
            if monday <= s.scheduled_on <= sunday and s.subject_id in active_ids]
    completed = [s for s in week if s.status == "completed"]
    planned = [s for s in week if s.status == "planned"]
    skipped = [s for s in week if s.status == "skipped"]
    due = due_reviews(board.reviews, today, active_ids)
    return {
        "reference_date": today,
        "week_start": monday,
        "week_end": sunday,
        "active_subjects": len(active_ids),
        "week_sessions_total": len(week),
        "week_completed_sessions": len(completed),
        "week_planned_sessions": len(planned),
        "week_skipped_sessions": len(skipped),
        "week_planned_minutes": progress["planned_minutes"],
        "week_completed_minutes": progress["completed_minutes"],
        "goal_target_minutes": progress["target_minutes"],
        "goal_remaining_minutes": progress["remaining_minutes"],
        "goal_percent": progress["percent"],
        "status": progress["status"],
        "current_streak_days": current_streak(board.sessions, today, active_ids),
        "longest_streak_days": longest_streak(board.sessions, active_ids),
        "revision_due_count": len(due),
        "revision_due_topics": [r.topic for r in due],
    }
