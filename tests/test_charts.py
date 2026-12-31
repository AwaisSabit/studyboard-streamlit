from datetime import date

from studyboard.charts import (
    completion_by_subject, confidence_by_subject, minutes_by_day, minutes_by_subject,
)
from studyboard.seed import build_seed_board

REF = date(2026, 12, 31)


def test_minutes_by_subject_week_scope():
    board = build_seed_board(REF)
    rows = {r["subject"]: r for r in minutes_by_subject(board, REF)}
    assert set(rows) == {"Mathematics", "Physics", "English Literature", "Computer Science"}
    assert rows["Mathematics"] == {"subject": "Mathematics", "planned_minutes": 165,
                                   "completed_minutes": 60}
    total_planned = sum(r["planned_minutes"] for r in rows.values())
    total_completed = sum(r["completed_minutes"] for r in rows.values())
    assert (total_planned, total_completed) == (630, 195)


def test_minutes_by_day_covers_full_week():
    board = build_seed_board(REF)
    rows = minutes_by_day(board, REF)
    assert len(rows) == 7
    assert rows[0]["date"] == "2026-12-28"
    assert rows[0]["completed_minutes"] == 105  # 60 maths + 45 english, archived excluded
    assert rows[1]["completed_minutes"] == 90
    assert sum(r["completed_minutes"] for r in rows) == 195


def test_completion_by_subject_rates():
    board = build_seed_board(REF)
    rows = {r["subject"]: r for r in completion_by_subject(board)}
    assert rows["Mathematics"]["sessions"] == 7
    assert rows["Mathematics"]["completed"] == 5
    assert rows["Mathematics"]["completion_rate"] == 71.4


def test_confidence_by_subject_values():
    board = build_seed_board(REF)
    rows = {r["subject"]: r["average_confidence"] for r in confidence_by_subject(board)}
    assert rows["Mathematics"] == 3.6
    assert set(rows) == {"Mathematics", "Physics", "English Literature", "Computer Science"}
