import pytest

from studyboard.timer import FocusTimer


def test_timer_starts_at_focus_duration():
    timer = FocusTimer()
    assert timer.phase == "focus"
    assert timer.remaining_label == "25:00"


def test_timer_rejects_bad_durations():
    with pytest.raises(ValueError):
        FocusTimer(focus_minutes=0)
    with pytest.raises(ValueError):
        FocusTimer(cycles_before_long_break=0)


def test_tick_only_counts_while_running():
    timer = FocusTimer(focus_minutes=1)
    timer.tick(30)
    assert timer.remaining_seconds == 60
    timer.start().tick(30)
    assert timer.remaining_seconds == 30


def test_focus_completion_moves_to_short_break():
    timer = FocusTimer(focus_minutes=1, short_break_minutes=1)
    timer.start().tick(60)
    assert timer.phase == "short_break"
    assert timer.completed_focus_sessions == 1
    assert timer.total_focus_minutes == 1


def test_long_break_after_configured_cycles():
    timer = FocusTimer(focus_minutes=1, short_break_minutes=1, long_break_minutes=2,
                       cycles_before_long_break=2)
    timer.start().tick(60 + 60 + 60)
    assert timer.phase == "long_break"
    assert timer.remaining_seconds == 120


def test_tick_carries_over_multiple_phases():
    timer = FocusTimer(focus_minutes=1, short_break_minutes=1)
    timer.start().tick(150)
    assert timer.phase == "focus"
    assert timer.remaining_seconds == 30


def test_pause_reset_skip_and_finish():
    timer = FocusTimer(focus_minutes=1, short_break_minutes=1)
    timer.start().tick(10).pause().tick(10)
    assert timer.remaining_seconds == 50
    timer.skip_phase()
    assert timer.phase == "short_break"
    timer.reset()
    assert timer.phase == "focus" and timer.completed_focus_sessions == 0
    timer.finish()
    assert timer.phase == "done" and not timer.running
