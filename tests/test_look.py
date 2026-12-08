"""The looks: Console is the default, every theme has every colour, the
font loader fails quietly, and (with a display) the window builds in
Console and in a plain look."""

import os
import tempfile
import unittest

from hf_contact import fonts, themes

BASE = {"BG", "PANEL", "FIELD", "FG", "DIM", "ACCENT", "WARM", "GREEN", "RED", "GRAY", "BORDER", "BTN",
        "BTN_ACTIVE", "BTN_PRESS", "GO", "GO_ACTIVE", "GO_PRESS", "GO_FG", "STOP", "STOP_ACTIVE",
        "STOP_PRESS", "STOP_FG"}
SCREEN = {"BEZEL", "BEZEL_BORDER", "GLASS", "GLASS_BORDER", "READOUT", "SCREEN_FG", "INFO", "INFO_HI",
          "GHOST", "TAG_BORDER", "BTN_EDGE", "GO_EDGE"}


class Looks(unittest.TestCase):
    def test_console_is_the_default(self):
        self.assertEqual(themes.DEFAULT, "console")
        self.assertEqual(themes.CHOICES[0], ("console", "Console"))
        self.assertIs(themes.get("nonsense"), themes.THEMES["console"])
        self.assertEqual(themes.by_label("AG7JC"), "ag7jc")

    def test_every_theme_has_every_colour(self):
        for name, pal in themes.THEMES.items():
            self.assertLessEqual(BASE, set(pal), name)
            if pal.get("console"):
                self.assertLessEqual(SCREEN, set(pal), name)

    def test_font_ships_and_missing_font_is_quiet(self):
        self.assertTrue(fonts.font_file().is_file())
        self.assertFalse(fonts.load(os.path.join(tempfile.mkdtemp(), "nope.ttf")))


@unittest.skipUnless(os.environ.get("DISPLAY"), "needs a display (xvfb-run)")
class Window(unittest.TestCase):
    def build(self, look):
        os.environ["XDG_CONFIG_HOME"] = tempfile.mkdtemp()
        import tkinter as tk
        from hf_contact import app as appmod
        for n in ("_fetch_stations", "_check_update", "_refresh_live"):
            setattr(appmod.App, n, lambda self: None)
        appmod.apply_theme(look)
        root = tk.Tk()
        try:
            a = appmod.App(root)
            root.update()
            a._set_light(appmod.GREEN)
            a._show_live({"callsign": "AG7JC", "status": "listening", "updated": "2000-01-01T00:00:00Z"})
            for b in (a.echo_btn, a.send_btn):
                b.state(["disabled"])
                self.assertTrue(b.instate(["disabled"]))
                b.state(["!disabled"])
            root.update()
            if appmod.CONSOLE:
                return {w: getattr(a, w).cget("text") for w in ("lamp", "live_tag", "freq_lbl")}
            return {}
        finally:
            root.destroy()

    def test_console(self):
        from hf_contact import app as appmod
        seen = self.build("console")
        self.assertTrue(appmod.CONSOLE)
        self.assertEqual(seen, {"lamp": "LINKED", "live_tag": "OFF AIR",       # updated long ago
                                "freq_lbl": "14.105"})

    def test_plain_look(self):
        from hf_contact import app as appmod
        self.build("ag7jc")
        self.assertFalse(appmod.CONSOLE)


if __name__ == "__main__":
    unittest.main()
