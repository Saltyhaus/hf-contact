"""
Share Tech Mono (assets/fonts, SIL Open Font License) for the Console look:
the call, the frequency and the buttons. It's loaded for HF Contact only --
nothing is installed on the computer.

  - Linux: fontconfig is told about the file (FcConfigAppFontAddFile), which
    Tk's Xft fonts use.
  - Windows: AddFontResourceExW with FR_PRIVATE (this process only).

Call load() before the Tk window is made. If it can't load, mono() is Tk's
own fixed font and the look still works.
"""

import ctypes
import ctypes.util
import sys
from pathlib import Path

FAMILY = "Share Tech Mono"
_FILE = "ShareTechMono-Regular.ttf"
_loaded = False


def font_file():
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base / "assets" / "fonts" / _FILE


def load(path=None):
    """True if the font file was handed to the system's font loader."""
    global _loaded
    p = Path(path) if path else font_file()
    if not p.is_file():
        return False
    try:
        if sys.platform == "win32":
            _loaded = ctypes.windll.gdi32.AddFontResourceExW(str(p), 0x10, 0) > 0     # FR_PRIVATE
        else:
            name = ctypes.util.find_library("fontconfig")
            if not name:
                return False
            fc = ctypes.CDLL(name)
            fc.FcConfigAppFontAddFile.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
            fc.FcConfigAppFontAddFile.restype = ctypes.c_int
            _loaded = bool(fc.FcConfigAppFontAddFile(None, str(p).encode()))
    except (OSError, AttributeError, ctypes.ArgumentError):
        return False
    return _loaded


def mono(root):
    """The family to use for readouts: Share Tech Mono if Tk can see it."""
    try:
        from tkinter import font
        if FAMILY in font.families(root):
            return FAMILY
    except Exception:
        pass
    return "TkFixedFont"
