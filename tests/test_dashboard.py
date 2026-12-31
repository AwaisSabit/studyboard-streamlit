from datetime import date, timedelta

from studyboard.dashboard import dashboard_metrics
from studyboard.filters import filter_sessions
from studyboard.seed import build_seed_board
from studyboard.storage import BoardData

REF = date(2026, 12, 31)


def test_seeded_dashboard_reconciles_same_week_scope():
    board = build_seed_board(REF)
    metrics = dashboard_metrics(board, REF)
    assert metrics["week_start"] == date(2026, 12, 28)
    assert metrics["week_end"] == date(2027, 1, 3)
    assert metrics["active_subjects"] == 4
    assert metrics["week_sessions_total"] == 12
    assert metrics["week_completed_sessions"] == 4
    assert metrics["week_planned_sessions"] == 7
    assert metrics["week_skipped_sessions"] == 1
    assert (metrics["week_completed_sessions"] + metrics["week_planned_sessions"]
            + metrics["week_skipped_sessions"] == metrics["week_sessions_total"])
    assert metrics["week_planned_minutes"] == 630
    assert metrics["week_completed_minutes"] == 195
    assert metrics["goal_target_minutes"] == 600
    assert metrics["goal_remaining_minutes"] == 405
    assert metrics["goal_percent"] == 32.5
    assert metrics["revision_due_count"] == 3
    assert metrics["longest_streak_days"] == 10


def test_archived_subject_never_counts_toward_aggregates():
    board = build_seed_board(REF)
    without_archived = BoardData(
        subjects=[s for s in board.subjects if not s.archived],
        sessions=[s for s in board.sessions if s.subject_id != "geography"],
        goals=board.goals,
        reviews=[r for r in board.reviews if r.subject_id != "geography"],
    )
    assert dashboard_metrics(board, REF) == dashboard_metrics(without_archived, REF)


def test_empty_board_reads_unknown_not_degraded():
    metrics = dashboard_metrics(BoardData(), REF)
    assert metrics["status"] == "unknown"
    assert metrics["week_sessions_total"] == 0
    assert metrics["goal_percent"] is None


def test_filter_sessions_by_subject_status_and_query():
    board = build_seed_board(REF)
    rows = filter_sessions(board.sessions, subject_ids=["maths"], statuses=["planned"])
    assert [s.title for s in rows] == ["Fractions drill", "Statistics intro"]
    rows = filter_sessions(board.sessions, query="algebra")
    assert {s.title for s in rows} == {"Algebra revision", "Simultaneous equations"}


def test_filter_sessions_by_date_range():
    board = build_seed_board(REF)
    monday = date(2026, 12, 28)
    rows = filter_sessions(board.sessions, date_from=monday, date_to=monday + timedelta(days=1))
    assert len(rows) == 5  # includes archived subject rows; caller scopes subjects
