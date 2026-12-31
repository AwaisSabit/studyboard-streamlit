"""Core data models for subjects, sessions, goals and revision topics."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date

SESSION_STATUSES = ("planned", "completed", "skipped")


def _clean_name(value: str, label: str) -> str:
    name = str(value).strip()
    if not name:
        raise ValueError(f"{label} must not be empty")
    return name


@dataclass
class Subject:
    id: str
    name: str
    color: str = "#2563EB"
    weekly_target_minutes: int = 180
    archived: bool = False
    created_on: date = field(default_factory=date.today)

    def __post_init__(self):
        self.id = _clean_name(self.id, "subject id")
        self.name = _clean_name(self.name, "subject name")
        if self.weekly_target_minutes < 0:
            raise ValueError("weekly target must not be negative")
        if not str(self.color).startswith("#") or len(str(self.color)) != 7:
            raise ValueError("color must be a hex value like #2563EB")

    def to_dict(self):
        data = asdict(self)
        data["created_on"] = self.created_on.isoformat()
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data["id"], name=data["name"], color=data.get("color", "#2563EB"),
            weekly_target_minutes=int(data.get("weekly_target_minutes", 180)),
            archived=bool(data.get("archived", False)),
            created_on=date.fromisoformat(data["created_on"]) if data.get("created_on") else date.today(),
        )


@dataclass
class Session:
    id: str
    subject_id: str
    title: str
    scheduled_on: date
    start_minute: int = 540
    planned_minutes: int = 60
    status: str = "planned"
    actual_minutes: int = 0
    confidence: int | None = None
    topic: str = ""
    notes: str = ""

    def __post_init__(self):
        self.id = _clean_name(self.id, "session id")
        self.subject_id = _clean_name(self.subject_id, "subject id")
        self.title = _clean_name(self.title, "session title")
        if self.status not in SESSION_STATUSES:
            raise ValueError(f"status must be one of {SESSION_STATUSES}")
        if not 0 <= self.start_minute < 24 * 60:
            raise ValueError("start minute must fall within a day")
        if self.planned_minutes <= 0:
            raise ValueError("planned minutes must be positive")
        if self.start_minute + self.planned_minutes > 24 * 60:
            raise ValueError("session must end before midnight")
        if self.actual_minutes < 0:
            raise ValueError("actual minutes must not be negative")
        if self.confidence is not None and not 1 <= self.confidence <= 5:
            raise ValueError("confidence must be between 1 and 5")
        if self.status == "completed" and self.actual_minutes == 0:
            self.actual_minutes = self.planned_minutes

    @property
    def end_minute(self) -> int:
        return self.start_minute + self.planned_minutes

    @property
    def start_label(self) -> str:
        return f"{self.start_minute // 60:02d}:{self.start_minute % 60:02d}"

    def to_dict(self):
        data = asdict(self)
        data["scheduled_on"] = self.scheduled_on.isoformat()
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data["id"], subject_id=data["subject_id"], title=data["title"],
            scheduled_on=date.fromisoformat(data["scheduled_on"]),
            start_minute=int(data.get("start_minute", 540)),
            planned_minutes=int(data.get("planned_minutes", 60)),
            status=data.get("status", "planned"),
            actual_minutes=int(data.get("actual_minutes", 0)),
            confidence=data.get("confidence"),
            topic=data.get("topic", ""), notes=data.get("notes", ""),
        )


@dataclass
class Goal:
    id: str
    name: str
    weekly_minutes: int
    subject_id: str | None = None
    active: bool = True

    def __post_init__(self):
        self.id = _clean_name(self.id, "goal id")
        self.name = _clean_name(self.name, "goal name")
        if self.weekly_minutes <= 0:
            raise ValueError("weekly goal minutes must be positive")

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        return cls(id=data["id"], name=data["name"],
                   weekly_minutes=int(data["weekly_minutes"]),
                   subject_id=data.get("subject_id"),
                   active=bool(data.get("active", True)))


@dataclass
class ReviewTopic:
    id: str
    subject_id: str
    topic: str
    last_reviewed_on: date
    interval_days: int = 1
    repetitions: int = 0
    ease_factor: float = 2.5

    def __post_init__(self):
        self.id = _clean_name(self.id, "review id")
        self.subject_id = _clean_name(self.subject_id, "subject id")
        self.topic = _clean_name(self.topic, "topic")
        if self.interval_days < 1:
            raise ValueError("interval must be at least one day")
        if self.repetitions < 0:
            raise ValueError("repetitions must not be negative")
        if self.ease_factor < 1.3:
            raise ValueError("ease factor must be at least 1.3")

    def to_dict(self):
        data = asdict(self)
        data["last_reviewed_on"] = self.last_reviewed_on.isoformat()
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(id=data["id"], subject_id=data["subject_id"], topic=data["topic"],
                   last_reviewed_on=date.fromisoformat(data["last_reviewed_on"]),
                   interval_days=int(data.get("interval_days", 1)),
                   repetitions=int(data.get("repetitions", 0)),
                   ease_factor=float(data.get("ease_factor", 2.5)))
