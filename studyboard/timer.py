"""Pomodoro-style focus timer logic, independent of any interface."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class FocusTimer:
    focus_minutes: int = 25
    short_break_minutes: int = 5
    long_break_minutes: int = 15
    cycles_before_long_break: int = 4
    phase: str = "focus"  # focus, short_break, long_break, done
    remaining_seconds: int | None = None
    completed_focus_sessions: int = 0
    running: bool = False

    def __post_init__(self):
        if self.focus_minutes <= 0 or self.short_break_minutes <= 0 or self.long_break_minutes <= 0:
            raise ValueError("timer durations must be positive")
        if self.cycles_before_long_break < 1:
            raise ValueError("cycles before a long break must be at least 1")
        if self.remaining_seconds is None:
            self.remaining_seconds = self.focus_minutes * 60

    @property
    def phase_label(self):
        return {"focus": "Focus", "short_break": "Short break",
                "long_break": "Long break", "done": "Done"}[self.phase]

    @property
    def remaining_label(self):
        minutes, seconds = divmod(max(self.remaining_seconds, 0), 60)
        return f"{minutes:02d}:{seconds:02d}"

    @property
    def total_focus_minutes(self):
        return self.completed_focus_sessions * self.focus_minutes

    def start(self):
        if self.phase != "done":
            self.running = True
        return self

    def pause(self):
        self.running = False
        return self

    def reset(self):
        self.phase = "focus"
        self.remaining_seconds = self.focus_minutes * 60
        self.completed_focus_sessions = 0
        self.running = False
        return self

    def _advance_phase(self):
        if self.phase == "focus":
            self.completed_focus_sessions += 1
            if self.completed_focus_sessions % self.cycles_before_long_break == 0:
                self.phase = "long_break"
                self.remaining_seconds = self.long_break_minutes * 60
            else:
                self.phase = "short_break"
                self.remaining_seconds = self.short_break_minutes * 60
        elif self.phase in ("short_break", "long_break"):
            self.phase = "focus"
            self.remaining_seconds = self.focus_minutes * 60

    def tick(self, seconds=1):
        """Move time forward; only counts while running."""
        if seconds < 0:
            raise ValueError("seconds must not be negative")
        if not self.running or self.phase == "done":
            return self
        remaining = seconds
        while remaining > 0:
            if remaining < self.remaining_seconds:
                self.remaining_seconds -= remaining
                remaining = 0
            else:
                remaining -= self.remaining_seconds
                self._advance_phase()
        return self

    def skip_phase(self):
        if self.phase != "done":
            self._advance_phase()
        return self

    def finish(self):
        self.phase = "done"
        self.remaining_seconds = 0
        self.running = False
        return self
