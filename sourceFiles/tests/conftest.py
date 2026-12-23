import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import device_key  # noqa: E402


@pytest.fixture(autouse=True)
def data_dir(tmp_path, monkeypatch):
    """Point every test at a throwaway vault directory."""
    monkeypatch.setenv("SECRETSPACE_DATA_DIR", str(tmp_path / "data"))
    return tmp_path / "data"


@pytest.fixture(autouse=True)
def no_real_keyring(monkeypatch):
    """
    No test reads or writes the login keyring of whoever runs it: here there
    is no keyring at all, unless a test brings its own (test_device_key).
    Programs that a test starts get a session bus that leads nowhere.
    """
    def none():
        raise device_key.NotReady(device_key.NOT_RUNNING)

    monkeypatch.setattr(device_key, "_library", none)
    monkeypatch.setenv("DBUS_SESSION_BUS_ADDRESS", "unix:path=/nonexistent/bus")
