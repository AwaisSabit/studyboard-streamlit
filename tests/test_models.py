from datetime import date

import pytest

from studyboard.models import Goal, ReviewTopic, Session, Subject


def test_subject_trims_name():
    assert Subject("s1", "  Maths  ").name == "Maths"


def test_subject_rejects_empty_name():
    with pytest.raises(ValueError):
        Subject("s1", "   ")


def test_subject_rejects_bad_color():
    with pytest.raises(ValueError):
        Subject("s1", "Maths", color="blue")


def test_subject_rejects_negative_target():
    with pytest.raises(ValueError):
        Subject("s1", "Maths", weekly_target_minutes=-1)


def test_session_end_and_label():
    s = Session("a", "s1", "Algebra", date(2026, 12, 28), start_minute=570, planned_minutes=45)
    assert s.end_minute == 615
    assert s.start_label == "09:30"


def test_completed_session_defaults_actual_to_planned():
    s = Session("a", "s1", "Algebra", date(2026, 12, 28), planned_minutes=50, status="completed")
    assert s.actual_minutes == 50


def test_session_rejects_unknown_status():
    with pytest.raises(ValueError):
        Session("a", "s1", "Algebra", date(2026, 12, 28), status="done")


def test_session_rejects_crossing_midnight():
    with pytest.raises(ValueError):
        Session("a", "s1", "Late", date(2026, 12, 28), start_minute=1410, planned_minutes=60)


def test_session_rejects_confidence_out_of_range():
    with pytest.raises(ValueError):
        Session("a", "s1", "Algebra", date(2026, 12, 28), confidence=6)


def test_goal_requires_positive_minutes():
    with pytest.raises(ValueError):
        Goal("g1", "Weekly", 0)


def test_review_topic_requires_minimum_interval():
    with pytest.raises(ValueError):
        ReviewTopic("r1", "s1", "Fractions", date(2026, 12, 28), interval_days=0)


def test_model_dict_round_trips():
    subject = Subject("s1", "Maths", created_on=date(2026, 12, 1))
    assert Subject.from_dict(subject.to_dict()) == subject
    session = Session("a", "s1", "Algebra", date(2026, 12, 28), confidence=4)
    assert Session.from_dict(session.to_dict()) == session
    goal = Goal("g1", "Weekly", 600)
    assert Goal.from_dict(goal.to_dict()) == goal
    review = ReviewTopic("r1", "s1", "Fractions", date(2026, 12, 28))
    assert ReviewTopic.from_dict(review.to_dict()) == review
