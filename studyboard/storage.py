"""Local JSON persistence for the whole board."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from .models import Goal, ReviewTopic, Session, Subject


@dataclass
class BoardData:
    subjects: list[Subject] = field(default_factory=list)
    sessions: list[Session] = field(default_factory=list)
    goals: list[Goal] = field(default_factory=list)
    reviews: list[ReviewTopic] = field(default_factory=list)

    def active_subjects(self):
        return [s for s in self.subjects if not s.archived]

    def active_subject_ids(self):
        return {s.id for s in self.active_subjects()}

    def subject_by_id(self, subject_id):
        for subject in self.subjects:
            if subject.id == subject_id:
                return subject
        return None

    def to_dict(self):
        return {
            "subjects": [s.to_dict() for s in self.subjects],
            "sessions": [s.to_dict() for s in self.sessions],
            "goals": [g.to_dict() for g in self.goals],
            "reviews": [r.to_dict() for r in self.reviews],
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            subjects=[Subject.from_dict(x) for x in data.get("subjects", [])],
            sessions=[Session.from_dict(x) for x in data.get("sessions", [])],
            goals=[Goal.from_dict(x) for x in data.get("goals", [])],
            reviews=[ReviewTopic.from_dict(x) for x in data.get("reviews", [])],
        )


def save_board(board: BoardData, path) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(board.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")
    return target


def load_board(path) -> BoardData:
    target = Path(path)
    if not target.exists():
        return BoardData()
    return BoardData.from_dict(json.loads(target.read_text(encoding="utf-8")))
