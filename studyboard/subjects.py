"""Subject management rules."""
from __future__ import annotations

import re

from .models import Subject


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    return slug or "subject"


def unique_subject_id(board, name: str) -> str:
    base = slugify(name)
    existing = {s.id for s in board.subjects}
    if base not in existing:
        return base
    number = 2
    while f"{base}-{number}" in existing:
        number += 1
    return f"{base}-{number}"


def add_subject(board, name, color="#2563EB", weekly_target_minutes=180):
    cleaned = str(name).strip()
    if not cleaned:
        raise ValueError("subject name must not be empty")
    for subject in board.subjects:
        if not subject.archived and subject.name.lower() == cleaned.lower():
            raise ValueError(f"an active subject named {cleaned!r} already exists")
    subject = Subject(unique_subject_id(board, cleaned), cleaned, color, weekly_target_minutes)
    board.subjects.append(subject)
    return subject


def rename_subject(board, subject_id, new_name):
    subject = board.subject_by_id(subject_id)
    if subject is None:
        raise ValueError("subject not found")
    cleaned = str(new_name).strip()
    if not cleaned:
        raise ValueError("subject name must not be empty")
    for other in board.subjects:
        if other.id != subject_id and not other.archived and other.name.lower() == cleaned.lower():
            raise ValueError(f"an active subject named {cleaned!r} already exists")
    subject.name = cleaned
    return subject


def set_archived(board, subject_id, archived=True):
    subject = board.subject_by_id(subject_id)
    if subject is None:
        raise ValueError("subject not found")
    subject.archived = bool(archived)
    return subject


def subject_session_counts(board, include_archived=False):
    counts = {}
    for subject in board.subjects:
        if subject.archived and not include_archived:
            continue
        counts[subject.id] = sum(1 for s in board.sessions if s.subject_id == subject.id)
    return counts
