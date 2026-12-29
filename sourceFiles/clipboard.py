"""
The clipboard, through Tk.

On Linux pyperclip needs xclip, xsel or wl-clipboard installed and fails
without them. Tk's own clipboard needs nothing: it works on X11 and, through
XWayland, on Wayland desktops. It also suits a password manager: on X11 the
clipboard belongs to the program that copied, so what SecretSpace copied is gone
once SecretSpace closes -- unless a clipboard manager kept its own copy. A
secret carries a hint that asks it not to.
"""

import tkinter as tk


#: The clipboard's extra target that says "from a password manager": KDE's
#: Klipper leaves a text with it out of its history, and so do others
#: (CopyQ, KeePassXC's own convention). Its value is the word "secret".
HINT = "x-kde-passwordManagerHint"


def copy(root, text: str, secret: bool = False) -> None:
    """Put ``text`` on the clipboard. Raises tk.TclError if it cannot."""
    root.clipboard_clear()
    if secret:                      # first: never the text without it
        root.clipboard_append("secret", type=HINT)
    root.clipboard_append(text)
    # Hand it to the X server now, not at the next idle moment.
    root.update_idletasks()


def paste(root):
    """What the clipboard holds as text, or None if empty or not text."""
    try:
        return root.clipboard_get()
    except tk.TclError:
        return None
