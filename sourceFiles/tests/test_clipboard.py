"""The Tk clipboard wrapper, against a stand-in root: no display needed."""

import tkinter as tk

import clipboard


class FakeRoot:
    def __init__(self):
        self.content = None
        self.hints, self.order = {}, []
        self.flushed = 0

    def clipboard_clear(self):
        self.content = None
        self.hints, self.order = {}, []

    def clipboard_append(self, text, type=None):
        self.order.append(type)
        if type:
            self.hints[type] = text
        else:
            self.content = (self.content or "") + text

    def clipboard_get(self):
        if self.content is None:
            raise tk.TclError("CLIPBOARD selection doesn't exist")
        return self.content

    def update_idletasks(self):
        self.flushed += 1


def test_copy_replaces_what_was_there():
    root = FakeRoot()
    clipboard.copy(root, "old")
    clipboard.copy(root, "secret")
    assert clipboard.paste(root) == "secret"
    assert root.flushed == 2


def test_an_empty_clipboard_reads_as_none():
    assert clipboard.paste(FakeRoot()) is None


def test_a_secret_carries_the_hint_and_other_text_does_not():
    root = FakeRoot()
    clipboard.copy(root, "secret text", secret=True)
    assert clipboard.paste(root) == "secret text"
    assert root.hints == {"x-kde-passwordManagerHint": "secret"}
    assert root.order[0] == clipboard.HINT          # never the text alone
    clipboard.copy(root, "a username")
    assert clipboard.paste(root) == "a username" and root.hints == {}


def test_the_hint_is_on_a_real_clipboard():
    """As a clipboard manager asks for it, over X11."""
    import pytest
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("no display")
    try:
        root.withdraw()
        clipboard.copy(root, "pässwörd", secret=True)
        assert clipboard.paste(root) == "pässwörd"
        assert root.selection_get(selection="CLIPBOARD",
                                  type=clipboard.HINT) == "secret"
        clipboard.copy(root, "")
        assert not clipboard.paste(root)
        with pytest.raises(tk.TclError):
            root.selection_get(selection="CLIPBOARD", type=clipboard.HINT)
    finally:
        root.destroy()


def test_the_app_and_the_command_line_give_the_hint(monkeypatch):
    import pytest
    gui = pytest.importorskip("gui", reason="needs tkinter")
    given = []
    monkeypatch.setattr(clipboard, "copy", lambda root, text, secret=False:
                        given.append((text, secret)))

    class App:
        _copy = gui.PasswordManagerGUI._copy
        _clip_job = None

        class root:
            after = staticmethod(lambda ms, work: "job")
        toast = staticmethod(lambda *a: None)
    app = App()
    app._copy("pw", "copied", sensitive=True)
    app._copy("name", "copied")
    assert given == [("pw", True), ("name", False)]
