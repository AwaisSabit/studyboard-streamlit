from datetime import date, timedelta

import pytest

from studyboard.models import Session
from studyboard.planning import (
    complete_session, find_conflicts, plan_session, sessions_on, sessions_overlap,
    suggest_next_slot,
)
from studyboard.seed import build_seed_board, week_start

REF = date(2026, 12, 31)
MONDAY = week_start(REF)


def test_overlap_same_day():
    a = Session("a", "maths", "A", MONDAY, start_minute=540, planned_minutes=60)
    b = Session("b", "maths", "B", MONDAY, start_minute=570, planned_minutes=60)
    c = Session("c", "maths", "C", MONDAY, start_minute=600, planned_minutes=60)
    assert sessions_overlap(a, b)
    assert not sessions_overlap(a, c)  # back to back is fine


def test_no_overlap_on_different_days():
    a = Session("a", "maths", "A", MONDAY, start_minute=540, planned_minutes=60)
    b = Session("b", "maths", "B", MONDAY + timedelta(days=1), start_minute=540, planned_minutes=60)
    assert not sessions_overlap(a, b)


def test_skipped_sessions_do_not_conflict():
    board = build_seed_board(REF)
    thursday = MONDAY + timedelta(days=3)
    candidate = Session("x", "maths", "Extra", thursday, start_minute=600, planned_minutes=30)
    titles = [c.title for c in find_conflicts(candidate, board.sessions)]
    assert titles == ["Heat transfer"]


def test_plan_session_rejects_clash_and_archived_subject():
    board = build_seed_board(REF)
    with pytest.raises(ValueError):
        plan_session(board, "maths", "Clash", MONDAY, start_minute=540, planned_minutes=60)
    with pytest.raises(ValueError):
        plan_session(board, "geography", "Maps", MONDAY + timedelta(days=5),
                     start_minute=540, planned_minutes=30)


def test_plan_session_adds_when_free():
    board = build_seed_board(REF)
    session = plan_session(board, "maths", "Evening revision", MONDAY,
                           start_minute=1080, planned_minutes=45)
    assert session.status == "planned"
    assert session in board.sessions


def test_complete_session_records_actual_and_confidence():
    board = build_seed_board(REF)
    planned = next(s for s in board.sessions if s.status == "planned")
    done = complete_session(board, planned.id, actual_minutes=40, confidence=4)
    assert done.status == "completed" and done.actual_minutes == 40 and done.confidence == 4
    with pytest.raises(ValueError):
        complete_session(board, "missing")


def test_suggest_next_slot_skips_busy_time():
    board = build_seed_board(REF)
    # Monday active sessions run 09:00-10:00 and 11:00-11:45.
    assert suggest_next_slot(board.sessions, MONDAY, 45) == 600
    assert suggest_next_slot(board.sessions, MONDAY, 600) is None


def test_sessions_on_filters_archived_subjects():
    board = build_seed_board(REF)
    rows = sessions_on(board.sessions, MONDAY, board.active_subject_ids())
    assert [s.title for s in rows] == ["Algebra revision", "Novel chapter notes"]
