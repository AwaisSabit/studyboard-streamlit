from datetime import date

from studyboard.models import Goal, ReviewTopic, Session, Subject
from studyboard.storage import BoardData, load_board, save_board


def sample_board():
    return BoardData(
        subjects=[Subject("s1", "Maths"), Subject("s2", "Old", archived=True)],
        sessions=[Session("a", "s1", "Algebra", date(2026, 12, 28), status="completed", confidence=4)],
        goals=[Goal("g1", "Weekly study", 600)],
        reviews=[ReviewTopic("r1", "s1", "Fractions", date(2026, 12, 27))],
    )


def test_save_and_load_round_trip(tmp_path):
    path = tmp_path / "board.json"
    save_board(sample_board(), path)
    loaded = load_board(path)
    assert loaded.to_dict() == sample_board().to_dict()


def test_load_missing_file_returns_empty_board(tmp_path):
    board = load_board(tmp_path / "missing.json")
    assert board.subjects == [] and board.sessions == []


def test_save_creates_parent_folders(tmp_path):
    path = tmp_path / "nested" / "deep" / "board.json"
    save_board(sample_board(), path)
    assert path.exists()


def test_active_subjects_exclude_archived():
    board = sample_board()
    assert [s.id for s in board.active_subjects()] == ["s1"]
    assert board.active_subject_ids() == {"s1"}


def test_subject_lookup_returns_none_when_missing():
    assert sample_board().subject_by_id("nope") is None
