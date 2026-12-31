from datetime import date

from studyboard.seed import build_seed_board, week_start

REF = date(2026, 12, 31)  # a Thursday


def test_week_start_is_monday():
    assert week_start(REF) == date(2026, 12, 28)
    assert week_start(date(2026, 12, 28)) == date(2026, 12, 28)
    assert week_start(date(2027, 1, 3)) == date(2026, 12, 28)


def test_seed_has_active_and_archived_subjects():
    board = build_seed_board(REF)
    assert len(board.active_subjects()) == 4
    assert [s.name for s in board.subjects if s.archived] == ["Geography"]


def test_seed_current_week_counts_reconcile():
    board = build_seed_board(REF)
    monday = week_start(REF)
    active = board.active_subject_ids()
    week = [s for s in board.sessions
            if monday <= s.scheduled_on <= monday.fromordinal(monday.toordinal() + 6)
            and s.subject_id in active]
    completed = [s for s in week if s.status == "completed"]
    planned = [s for s in week if s.status == "planned"]
    skipped = [s for s in week if s.status == "skipped"]
    assert len(week) == 12
    assert len(completed) + len(planned) + len(skipped) == len(week)
    assert (len(completed), len(planned), len(skipped)) == (4, 7, 1)


def test_seed_ids_are_unique():
    board = build_seed_board(REF)
    ids = [s.id for s in board.sessions]
    assert len(ids) == len(set(ids))


def test_seed_has_goals_and_reviews():
    board = build_seed_board(REF)
    assert board.goals[0].weekly_minutes == 600
    assert len(board.reviews) == 5
