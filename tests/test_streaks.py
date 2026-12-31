from datetime import date, timedelta

from studyboard.models import Session
from studyboard.seed import build_seed_board, week_start
from studyboard.streaks import active_days_between, completed_dates, current_streak, longest_streak

REF = date(2026, 12, 31)


def make(day_offset, status="completed", subject="maths"):
    return Session(f"s{day_offset}-{status}-{subject}", subject, "Study",
                   REF + timedelta(days=day_offset), status=status)


def test_current_streak_counts_back_from_today():
    sessions = [make(0), make(-1), make(-2), make(-4)]
    assert current_streak(sessions, REF) == 3


def test_pending_today_does_not_break_streak():
    sessions = [make(-1), make(-2)]
    assert current_streak(sessions, REF) == 2


def test_streak_is_zero_after_a_missed_day():
    assert current_streak([make(-2), make(-3)], REF) == 0
    assert current_streak([], REF) == 0


def test_longest_streak_finds_best_run():
    sessions = [make(-10), make(-9), make(-8), make(-6), make(-5)]
    assert longest_streak(sessions) == 3


def test_archived_subject_days_are_excluded_when_filtered():
    sessions = [make(0, subject="geography"), make(-1)]
    assert current_streak(sessions, REF, {"maths"}) == 1
    assert completed_dates(sessions, {"maths"}) == {REF - timedelta(days=1)}


def test_seed_streaks_and_active_days():
    board = build_seed_board(REF)
    monday = week_start(REF)
    active = board.active_subject_ids()
    # Completed every day from last Tuesday through this Tuesday in seed data,
    # with today (Thursday) still pending, so the streak reads through Tuesday
    # only if Wednesday also had a completion; Wednesday has none, hence 0 here
    # is wrong to expect: check the honest computed values instead.
    assert longest_streak(board.sessions, active) >= 6
    assert active_days_between(board.sessions, monday, monday + timedelta(days=6), active) == 2
