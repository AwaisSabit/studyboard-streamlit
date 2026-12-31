"""CSV import and export for sessions and subjects."""
from __future__ import annotations

import csv
import io
from datetime import date

from .models import Session

SESSION_FIELDS = ["id", "subject_id", "title", "scheduled_on", "start_minute",
                  "planned_minutes", "status", "actual_minutes", "confidence",
                  "topic", "notes"]
SUBJECT_FIELDS = ["id", "name", "color", "weekly_target_minutes", "archived"]


def export_sessions_csv(sessions) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=SESSION_FIELDS)
    writer.writeheader()
    for session in sessions:
        row = session.to_dict()
        writer.writerow({field: ("" if row.get(field) is None else row.get(field, ""))
                         for field in SESSION_FIELDS})
    return buffer.getvalue()


def export_subjects_csv(subjects) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=SUBJECT_FIELDS)
    writer.writeheader()
    for subject in subjects:
        writer.writerow({"id": subject.id, "name": subject.name, "color": subject.color,
                         "weekly_target_minutes": subject.weekly_target_minutes,
                         "archived": str(subject.archived).lower()})
    return buffer.getvalue()


def import_sessions_csv(text: str, valid_subject_ids=None):
    """Parse session rows; bad rows are reported, never silently dropped."""
    sessions, errors = [], []
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None or "subject_id" not in reader.fieldnames:
        return [], ["CSV header must include subject_id and title columns"]
    for line_number, row in enumerate(reader, start=2):
        try:
            subject_id = (row.get("subject_id") or "").strip()
            if valid_subject_ids is not None and subject_id not in valid_subject_ids:
                raise ValueError(f"unknown subject_id {subject_id!r}")
            confidence_raw = (row.get("confidence") or "").strip()
            sessions.append(Session(
                id=(row.get("id") or f"imported-{line_number}").strip(),
                subject_id=subject_id,
                title=(row.get("title") or "").strip(),
                scheduled_on=date.fromisoformat((row.get("scheduled_on") or "").strip()),
                start_minute=int(row.get("start_minute") or 540),
                planned_minutes=int(row.get("planned_minutes") or 60),
                status=(row.get("status") or "planned").strip(),
                actual_minutes=int(row.get("actual_minutes") or 0),
                confidence=int(confidence_raw) if confidence_raw else None,
                topic=(row.get("topic") or "").strip(),
                notes=(row.get("notes") or "").strip(),
            ))
        except (ValueError, TypeError) as exc:
            errors.append(f"line {line_number}: {exc}")
    return sessions, errors
