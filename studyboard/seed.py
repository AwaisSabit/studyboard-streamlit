"""Seeded demo data, built relative to a reference date.

Sessions are spread across the current week (Monday to Sunday) and the two
weeks before it, so the dashboard, streaks and charts have honest numbers
to show on first view. One archived subject is included on purpose: its
sessions must never count toward headline aggregates.
"""
from __future__ import annotations

from datetime import date, timedelta

from .models import Goal, ReviewTopic, Session, Subject
from .storage import BoardData


def week_start(reference: date) -> date:
    """Monday of the week containing ``reference``."""
    return reference - timedelta(days=reference.weekday())


def build_seed_board(reference: date | None = None) -> BoardData:
    today = reference or date.today()
    monday = week_start(today)
    subjects = [
        Subject("maths", "Mathematics", "#2563EB", 240, created_on=monday - timedelta(days=21)),
        Subject("physics", "Physics", "#7C3AED", 180, created_on=monday - timedelta(days=21)),
        Subject("english", "English Literature", "#059669", 150, created_on=monday - timedelta(days=21)),
        Subject("computing", "Computer Science", "#EA580C", 210, created_on=monday - timedelta(days=21)),
        Subject("geography", "Geography", "#6B7280", 120, archived=True,
                created_on=monday - timedelta(days=40)),
    ]
    sessions = []
    counter = 0

    def add(subject_id, title, day_offset, start, minutes, status, confidence=None, topic=""):
        nonlocal counter
        counter += 1
        sessions.append(Session(
            id=f"seed-{counter:03d}", subject_id=subject_id, title=title,
            scheduled_on=monday + timedelta(days=day_offset), start_minute=start,
            planned_minutes=minutes, status=status, confidence=confidence, topic=topic,
        ))

    # Two weeks ago and last week: completed history for streaks and charts.
    add("maths", "Quadratic equations", -14, 540, 60, "completed", 3, "Quadratics")
    add("physics", "Newton laws practice", -13, 600, 45, "completed", 4, "Mechanics")
    add("english", "Essay planning", -12, 540, 45, "completed", 4, "Essay structure")
    add("computing", "Python functions", -11, 660, 60, "completed", 5, "Functions")
    add("maths", "Trigonometry basics", -10, 540, 60, "completed", 3, "Trigonometry")
    add("physics", "Energy and work", -9, 600, 45, "skipped", None, "Energy")
    add("english", "Poetry analysis", -8, 540, 45, "completed", 4, "Poetry")
    add("maths", "Simultaneous equations", -7, 540, 60, "completed", 4, "Algebra")
    add("computing", "Lists and dictionaries", -6, 660, 60, "completed", 4, "Data structures")
    add("physics", "Waves introduction", -5, 600, 45, "completed", 3, "Waves")
    add("english", "Reading comprehension", -4, 540, 45, "completed", 5, "Comprehension")
    add("maths", "Geometry proofs", -3, 540, 60, "completed", 4, "Geometry")
    add("computing", "Loops and conditionals", -2, 660, 45, "completed", 5, "Control flow")
    add("physics", "Electric circuits", -1, 600, 60, "completed", 4, "Circuits")
    # Current week: a mix of completed, still planned and one skipped.
    add("maths", "Algebra revision", 0, 540, 60, "completed", 4, "Algebra")
    add("english", "Novel chapter notes", 0, 660, 45, "completed", 4, "Novel study")
    add("physics", "Motion graphs", 1, 600, 45, "completed", 3, "Motion")
    add("computing", "String methods", 1, 720, 45, "completed", 5, "Strings")
    add("maths", "Fractions drill", 2, 540, 45, "planned", None, "Fractions")
    add("english", "Vocabulary building", 2, 660, 30, "planned", None, "Vocabulary")
    add("physics", "Heat transfer", 3, 600, 60, "planned", None, "Heat")
    add("computing", "File handling", 3, 720, 60, "planned", None, "Files")
    add("maths", "Statistics intro", 4, 540, 60, "planned", None, "Statistics")
    add("english", "Grammar practice", 4, 660, 30, "skipped", None, "Grammar")
    add("computing", "Mini project work", 5, 600, 90, "planned", None, "Project")
    add("physics", "Weekly problem set", 6, 600, 60, "planned", None, "Problems")
    # Archived subject sessions inside the current week: excluded everywhere.
    add("geography", "Map skills", 0, 480, 45, "completed", 5, "Maps")
    add("geography", "River systems", 2, 480, 45, "planned", None, "Rivers")

    goals = [
        Goal("goal-weekly", "Weekly study goal", 600),
        Goal("goal-maths", "Mathematics weekly target", 240, subject_id="maths"),
    ]
    reviews = [
        ReviewTopic("rev-1", "maths", "Fractions", monday - timedelta(days=3), interval_days=3, repetitions=2),
        ReviewTopic("rev-2", "physics", "Electric circuits", monday - timedelta(days=1), interval_days=1, repetitions=1),
        ReviewTopic("rev-3", "english", "Poetry devices", monday - timedelta(days=6), interval_days=7, repetitions=3),
        ReviewTopic("rev-4", "computing", "Python functions", monday - timedelta(days=10), interval_days=14, repetitions=4),
        ReviewTopic("rev-5", "geography", "Map symbols", monday - timedelta(days=5), interval_days=2, repetitions=1),
    ]
    return BoardData(subjects=subjects, sessions=sessions, goals=goals, reviews=reviews)
