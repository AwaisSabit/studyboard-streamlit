"""Subject mastery and confidence tracking from completed sessions."""
from __future__ import annotations


def confidence_records(sessions, subject_id):
    rows = [s for s in sessions if s.subject_id == subject_id
            and s.status == "completed" and s.confidence is not None]
    return sorted(rows, key=lambda s: s.scheduled_on)


def mastery_level(average):
    if average is None:
        return "unknown"
    if average >= 4.5:
        return "strong"
    if average >= 3.5:
        return "confident"
    if average >= 2.5:
        return "developing"
    return "needs attention"


def subject_mastery(sessions, subject_id):
    """Average and latest confidence; unknown when nothing is recorded yet."""
    records = confidence_records(sessions, subject_id)
    if not records:
        return {"subject_id": subject_id, "records": 0, "average_confidence": None,
                "latest_confidence": None, "level": "unknown", "trend": "unknown"}
    values = [s.confidence for s in records]
    average = round(sum(values) / len(values), 2)
    if len(values) >= 4:
        half = len(values) // 2
        early = sum(values[:half]) / half
        late = sum(values[half:]) / (len(values) - half)
        trend = "improving" if late > early else "steady" if late == early else "slipping"
    else:
        trend = "unknown"
    return {"subject_id": subject_id, "records": len(records),
            "average_confidence": average, "latest_confidence": values[-1],
            "level": mastery_level(average), "trend": trend}


def all_subject_mastery(board):
    return [dict(subject_mastery(board.sessions, s.id), name=s.name)
            for s in board.active_subjects()]
