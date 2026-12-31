# StudyBoard

A generic study-session planner and progress tracker built with Streamlit.
Plan sessions per subject, watch weekly progress against a goal, keep
study streaks alive, track confidence per subject, and let spaced
repetition tell you which topics are due for revision.

Built as part of a 30-day portfolio challenge, Nov–Dec 2026.

## Features

- Seeded demo data built relative to today: subjects, planned, completed
  and skipped sessions across the current and previous weeks, weekly
  goals, and revision topics. One archived subject is included to prove
  archived subjects never count toward headline totals.
- Dashboard headline metrics that reconcile: sessions, minutes, goal
  progress and revision counts all use the same Monday-to-Sunday week
  and active subjects only. An empty week reads "unknown", not behind.
- Session planning with overlap and conflict checks, plus a next free
  slot suggestion when a time clashes.
- Subject management: add, rename, archive and restore, with duplicate
  active-name protection.
- Pomodoro-style focus timer as a plain Python state machine
  (`studyboard/timer.py`): focus, short and long breaks, pause, skip.
- Streaks: current and longest, where a still-pending today does not
  break the streak.
- Weekly goal progress overall and per subject.
- Mastery tracking from 1-5 confidence scores on completed sessions,
  with level and trend; subjects with no records read "unknown".
- Spaced repetition (SM-2 style intervals and ease factor) with due and
  upcoming revision lists.
- Chart-ready data for minutes by subject, minutes by day, completion
  rates and confidence.
- CSV export for sessions and subjects, and CSV session import that
  reports bad rows by line number instead of dropping them silently.
- Local JSON persistence in the data layer (`studyboard/storage.py`).

## Project layout

- `app.py` — the Streamlit interface. It only renders; all rules live in
  the package below.
- `studyboard/` — logic package: models, storage, seed data, subjects,
  planning, timer, streaks, goals, mastery, revision, charts, CSV,
  filters and dashboard metrics. Tests import this package directly and
  never need the Streamlit UI.
- `tests/` — pytest suite for the logic package.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Then open the local address Streamlit prints (usually
http://localhost:8501).

## Run the tests

```bash
pip install pytest
pytest -q
```

## Honest limits

- Demo edits live in the Streamlit session; the JSON storage layer is
  available in code and covered by tests, but the interface does not yet
  save to disk automatically.
- The focus timer ticks when you press its buttons; there is no
  background countdown or sound.
- Single user, no accounts or sharing.

## License

MIT. See `LICENSE`.
