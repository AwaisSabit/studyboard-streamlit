from datetime import date

from studyboard.mastery import all_subject_mastery, mastery_level, subject_mastery
from studyboard.models import Session
from studyboard.seed import build_seed_board

REF = date(2026, 12, 31)


def test_mastery_level_bands_and_unknown():
    assert mastery_level(None) == "unknown"
    assert mastery_level(4.8) == "strong"
    assert mastery_level(3.9) == "confident"
    assert mastery_level(2.9) == "developing"
    assert mastery_level(1.5) == "needs attention"


def test_subject_without_records_is_unknown():
    result = subject_mastery([], "maths")
    assert result["level"] == "unknown"
    assert result["average_confidence"] is None


def test_seed_maths_mastery():
    board = build_seed_board(REF)
    result = subject_mastery(board.sessions, "maths")
    assert result["records"] == 5
    assert result["latest_confidence"] == 4
    assert result["average_confidence"] == 3.6


def test_improving_trend_detected():
    sessions = [
        Session(f"s{i}", "maths", "Study", date(2026, 12, 1 + i),
                status="completed", confidence=value)
        for i, value in enumerate([2, 2, 4, 5])
    ]
    assert subject_mastery(sessions, "maths")["trend"] == "improving"


def test_all_subject_mastery_excludes_archived():
    board = build_seed_board(REF)
    rows = all_subject_mastery(board)
    assert [r["subject_id"] for r in rows] == ["maths", "physics", "english", "computing"]
    assert all(r["records"] > 0 for r in rows)
