from datetime import date

from studyboard.goals import subject_targets, week_bounds, weekly_progress
from studyboard.models import Goal
from studyboard.seed import build_seed_board

REF = date(2026, 12, 31)


def test_week_bounds_are_monday_to_sunday():
    assert week_bounds(REF) == (date(2026, 12, 28), date(2027, 1, 3))


def test_seed_weekly_goal_numbers_reconcile():
    board = build_seed_board(REF)
    progress = weekly_progress(board.sessions, board.goals[0], REF, board.active_subject_ids())
    assert progress["session_count"] == 12
    assert progress["planned_minutes"] == 630
    assert progress["completed_minutes"] == 195
    assert progress["remaining_minutes"] == 600 - 195
    assert progress["percent"] == 32.5
    assert progress["status"] == "in progress"


def test_subject_scoped_goal_only_counts_that_subject():
    board = build_seed_board(REF)
    progress = weekly_progress(board.sessions, board.goals[1], REF, board.active_subject_ids())
    assert progress["completed_minutes"] == 60
    assert progress["target_minutes"] == 240


def test_empty_week_reads_unknown_not_behind():
    board = build_seed_board(REF)
    progress = weekly_progress([], Goal("g", "Weekly", 600), REF)
    assert progress["status"] == "unknown"
    assert progress["completed_minutes"] == 0


def test_achieved_goal_status():
    board = build_seed_board(REF)
    progress = weekly_progress(board.sessions, Goal("g", "Small", 120), REF,
                               board.active_subject_ids())
    assert progress["status"] == "achieved"
    assert progress["remaining_minutes"] == 0


def test_subject_targets_exclude_archived():
    board = build_seed_board(REF)
    rows = subject_targets(board, REF)
    assert [r["subject_id"] for r in rows] == ["maths", "physics", "english", "computing"]
    maths = rows[0]
    assert maths["completed_minutes"] == 60
    assert maths["planned_minutes"] == 60 + 45 + 60
