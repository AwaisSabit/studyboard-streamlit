"""StudyBoard: study-session planner and progress tracker.

All rules live in the ``studyboard`` package; this file only renders them.
"""
from datetime import date, timedelta

import streamlit as st

from studyboard.charts import minutes_by_day, minutes_by_subject
from studyboard.csv_io import export_sessions_csv, export_subjects_csv, import_sessions_csv
from studyboard.dashboard import dashboard_metrics
from studyboard.filters import filter_sessions
from studyboard.goals import subject_targets
from studyboard.mastery import all_subject_mastery
from studyboard.planning import complete_session, plan_session, suggest_next_slot
from studyboard.revision import due_date, due_reviews, record_review, upcoming_reviews
from studyboard.seed import build_seed_board
from studyboard.subjects import add_subject, set_archived
from studyboard.timer import FocusTimer

st.set_page_config(page_title="StudyBoard", page_icon="📚", layout="wide")

if "board" not in st.session_state:
    st.session_state.board = build_seed_board()
if "timer" not in st.session_state:
    st.session_state.timer = FocusTimer()

board = st.session_state.board
today = date.today()
metrics = dashboard_metrics(board, today)

st.title("📚 StudyBoard")
st.caption("Plan study sessions, track progress, and keep revision on schedule. "
           "Demo data is seeded relative to today; edits live in this session.")

with st.sidebar:
    st.header("Filters")
    subject_options = {s.name: s.id for s in board.active_subjects()}
    chosen_names = st.multiselect("Subjects", list(subject_options),
                                  default=list(subject_options))
    chosen_ids = [subject_options[name] for name in chosen_names]
    statuses = st.multiselect("Status", ["planned", "completed", "skipped"],
                              default=["planned", "completed", "skipped"])
    query = st.text_input("Search title or topic")
    if st.button("Reset demo data"):
        st.session_state.board = build_seed_board()
        st.rerun()

tab_dashboard, tab_planner, tab_subjects, tab_timer, tab_revision, tab_data = st.tabs(
    ["Dashboard", "Planner", "Subjects", "Focus timer", "Revision", "Import / export"])

with tab_dashboard:
    st.subheader(f"This week: {metrics['week_start']} to {metrics['week_end']}")
    cols = st.columns(4)
    cols[0].metric("Sessions this week", metrics["week_sessions_total"],
                   f"{metrics['week_completed_sessions']} completed")
    cols[1].metric("Completed minutes", metrics["week_completed_minutes"],
                   f"of {metrics['week_planned_minutes']} planned")
    goal_label = f"{metrics['goal_percent']}%" if metrics["goal_percent"] is not None else "unknown"
    cols[2].metric("Weekly goal", goal_label,
                   f"{metrics['goal_remaining_minutes']} min remaining")
    cols[3].metric("Revision due", metrics["revision_due_count"],
                   ", ".join(metrics["revision_due_topics"][:2]) or "nothing due")
    cols = st.columns(3)
    cols[0].metric("Current streak", f"{metrics['current_streak_days']} days")
    cols[1].metric("Longest streak", f"{metrics['longest_streak_days']} days")
    cols[2].metric("Status", metrics["status"])
    st.write("Completed minutes by day")
    st.bar_chart({row["weekday"]: row["completed_minutes"]
                  for row in minutes_by_day(board, today)})
    st.write("Planned vs completed minutes by subject")
    st.dataframe(minutes_by_subject(board, today))
    st.write("Weekly target progress by subject")
    st.dataframe(subject_targets(board, today))
    st.write("Confidence and mastery by subject")
    st.dataframe(all_subject_mastery(board))

with tab_planner:
    st.subheader("Plan a session")
    with st.form("plan-session"):
        subject_name = st.selectbox("Subject", list(subject_options))
        title = st.text_input("Title", "Revision session")
        topic = st.text_input("Topic")
        scheduled_on = st.date_input("Date", value=today)
        start_hour = st.slider("Start hour", 6, 21, 9)
        minutes = st.slider("Planned minutes", 15, 180, 60, step=15)
        submitted = st.form_submit_button("Add session")
    if submitted:
        try:
            session = plan_session(board, subject_options[subject_name], title,
                                   scheduled_on, start_minute=start_hour * 60,
                                   planned_minutes=minutes, topic=topic)
            st.success(f"Planned {session.title} on {session.scheduled_on}.")
        except ValueError as exc:
            st.error(str(exc))
            slot = suggest_next_slot(board.sessions, scheduled_on, minutes)
            if slot is not None:
                st.info(f"Next free slot that day starts at {slot // 60:02d}:{slot % 60:02d}.")
    st.subheader("Sessions")
    rows = filter_sessions(board.sessions, subject_ids=chosen_ids,
                           statuses=statuses, query=query)
    st.dataframe(
        [{"date": s.scheduled_on.isoformat(), "start": s.start_label,
          "subject": board.subject_by_id(s.subject_id).name if board.subject_by_id(s.subject_id) else s.subject_id,
          "title": s.title, "topic": s.topic, "minutes": s.planned_minutes,
          "status": s.status, "confidence": s.confidence} for s in rows],
        )
    planned = [s for s in rows if s.status == "planned"]
    if planned:
        choice = st.selectbox("Mark a planned session complete",
                              [f"{s.scheduled_on} {s.title}" for s in planned])
        confidence = st.slider("Confidence after the session", 1, 5, 4)
        if st.button("Complete selected session"):
            complete_session(board, planned[[f"{s.scheduled_on} {s.title}" for s in planned].index(choice)].id,
                             confidence=confidence)
            st.rerun()

with tab_subjects:
    st.subheader("Subjects")
    st.dataframe(
        [{"name": s.name, "weekly target (min)": s.weekly_target_minutes,
          "archived": s.archived} for s in board.subjects],
        )
    with st.form("add-subject"):
        new_name = st.text_input("New subject name")
        new_target = st.number_input("Weekly target minutes", 0, 2000, 180, step=15)
        add_clicked = st.form_submit_button("Add subject")
    if add_clicked:
        try:
            add_subject(board, new_name, weekly_target_minutes=int(new_target))
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))
    for subject in board.subjects:
        label = f"Restore {subject.name}" if subject.archived else f"Archive {subject.name}"
        if st.button(label, key=f"archive-{subject.id}"):
            set_archived(board, subject.id, archived=not subject.archived)
            st.rerun()
    st.caption("Archived subjects stay listed here but never count toward "
               "dashboard totals, streaks, goals or revision lists.")

with tab_timer:
    timer = st.session_state.timer
    st.subheader("Pomodoro focus timer")
    st.metric(timer.phase_label, timer.remaining_label,
              f"{timer.completed_focus_sessions} focus sessions done, "
              f"{timer.total_focus_minutes} focus minutes")
    cols = st.columns(5)
    if cols[0].button("Start"):
        timer.start()
    if cols[1].button("Pause"):
        timer.pause()
    if cols[2].button("Tick 1 minute"):
        timer.start().tick(60)
        st.rerun()
    if cols[3].button("Skip phase"):
        timer.skip_phase()
        st.rerun()
    if cols[4].button("Reset timer"):
        timer.reset()
        st.rerun()
    st.caption("The timer logic is a plain Python state machine in "
               "studyboard/timer.py; tick it a minute at a time here, or "
               "drive it from your own loop.")

with tab_revision:
    st.subheader("Revision due now")
    due = due_reviews(board.reviews, today, board.active_subject_ids())
    if not due:
        st.write("Nothing is due. Well done.")
    for review in due:
        subject = board.subject_by_id(review.subject_id)
        st.write(f"**{review.topic}** ({subject.name if subject else review.subject_id}) "
                 f"was due {due_date(review)}")
        quality = st.slider(f"Recall quality for {review.topic}", 0, 5, 4,
                            key=f"quality-{review.id}")
        if st.button(f"Record review: {review.topic}", key=f"review-{review.id}"):
            record_review(review, quality, today)
            st.rerun()
    st.subheader("Coming up in the next two weeks")
    for review in upcoming_reviews(board.reviews, today, days=14,
                                   active_subject_ids=board.active_subject_ids()):
        st.write(f"{review.topic}: due {due_date(review)}")

with tab_data:
    st.subheader("Export")
    st.download_button("Download sessions CSV", export_sessions_csv(board.sessions),
                       file_name="studyboard-sessions.csv", mime="text/csv")
    st.download_button("Download subjects CSV", export_subjects_csv(board.subjects),
                       file_name="studyboard-subjects.csv", mime="text/csv")
    st.subheader("Import sessions CSV")
    uploaded = st.file_uploader("Sessions CSV", type="csv")
    if uploaded is not None:
        sessions, errors = import_sessions_csv(
            uploaded.getvalue().decode("utf-8"), board.active_subject_ids())
        for error in errors:
            st.error(error)
        if sessions and st.button(f"Import {len(sessions)} sessions"):
            board.sessions.extend(sessions)
            st.success(f"Imported {len(sessions)} sessions.")
            st.rerun()
