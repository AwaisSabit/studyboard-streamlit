from datetime import date

from studyboard.csv_io import export_sessions_csv, export_subjects_csv, import_sessions_csv
from studyboard.seed import build_seed_board

REF = date(2026, 12, 31)


def test_sessions_csv_round_trip():
    board = build_seed_board(REF)
    text = export_sessions_csv(board.sessions)
    sessions, errors = import_sessions_csv(text, {s.id for s in board.subjects})
    assert errors == []
    assert len(sessions) == len(board.sessions)
    assert sessions[0].title == board.sessions[0].title
    assert sessions[0].confidence == board.sessions[0].confidence


def test_subjects_csv_export_lists_archived_flag():
    board = build_seed_board(REF)
    text = export_subjects_csv(board.subjects)
    assert "geography,Geography" in text
    assert "true" in text


def test_import_reports_bad_rows_with_line_numbers():
    text = (
        "id,subject_id,title,scheduled_on,start_minute,planned_minutes,status,actual_minutes,confidence,topic,notes\n"
        "x1,maths,Good row,2026-12-28,540,60,planned,0,,Algebra,\n"
        "x2,unknown,Bad subject,2026-12-28,540,60,planned,0,,,\n"
        "x3,maths,Bad date,28-12-2026,540,60,planned,0,,,\n"
    )
    sessions, errors = import_sessions_csv(text, {"maths"})
    assert [s.id for s in sessions] == ["x1"]
    assert len(errors) == 2
    assert errors[0].startswith("line 3")
    assert errors[1].startswith("line 4")


def test_import_rejects_missing_header():
    sessions, errors = import_sessions_csv("just some text\n")
    assert sessions == []
    assert errors
