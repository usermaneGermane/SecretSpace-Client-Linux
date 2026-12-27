"""The app locks once the computer was suspended, however short, and whatever
key woke it: Python's clock does not count that time."""

import pytest

gui = pytest.importorskip("gui", reason="needs tkinter")


class App:
    _idle_check = gui.PasswordManagerGUI._idle_check
    _start_idle_timer = gui.PasswordManagerGUI._start_idle_timer
    _mark_activity = gui.PasswordManagerGUI._mark_activity
    _cancel_idle_timer = lambda self: None
    current_user = "alice"
    asleep = 0.0

    class root:
        after = staticmethod(lambda ms, work: "job")

    def __init__(self):
        self.locked = []

    def _time_asleep(self):
        return self.asleep

    def lock_vault(self, auto=False):
        self.locked.append(auto)


@pytest.mark.parametrize("minutes, locks", [(10, [True]), (0, [])])
def test_a_suspend_locks_unless_auto_lock_is_off(monkeypatch, minutes, locks):
    monkeypatch.setattr(gui.appconfig, "autolock_minutes", lambda: minutes)
    app = App()
    app.asleep = 5000.0                     # suspends before this unlock
    app._start_idle_timer()
    app._idle_check()
    assert app.locked == []
    app.asleep += 60
    app._mark_activity()                    # the key that woke it
    app._idle_check()
    assert app.locked == locks


def test_the_clock_is_there():
    slept = gui.PasswordManagerGUI._time_asleep()
    assert slept > -1
