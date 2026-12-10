import os
import sys
import tempfile
import unittest
from unittest import mock

from hf_contact import mercury_version as mv


def fake(path, version=None):
    """A stand-in Mercury: answers -V like 1.9.21, or prints usage like 1.9.13."""
    with open(path, "w") as f:
        if version:
            f.write(f'#!/bin/sh\n[ "$1" = -V ] && printf "\\033[0;31mRhizomatica Mercury Version {version} '
                    f'(git edca701b)\\033[0m\\n" && exit 0\nsleep 30\n')
        else:
            f.write('#!/bin/sh\necho "Usage: mercury [-h] [-c cpu_nr] ..." >&2\nexit 255\n')
    os.chmod(path, 0o755)
    return path


@unittest.skipIf(sys.platform == "win32", "uses a fake /proc")
class Local(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.proc = os.path.join(self.d, "proc")
        os.makedirs(self.proc)

    def run_as(self, pid, name, exe):
        p = os.path.join(self.proc, str(pid))
        os.makedirs(p)
        with open(os.path.join(p, "comm"), "w") as f:
            f.write(name + "\n")
        os.symlink(exe, os.path.join(p, "exe"))

    def test_running_new_mercury(self):
        self.run_as(100, "mercury", fake(os.path.join(self.d, "mercury"), "1.9.21"))
        self.run_as(101, "bash", "/bin/sh")
        self.assertEqual(mv.local_version(self.proc), ("ok", "1.9.21"))

    def test_running_old_mercury(self):
        self.run_as(100, "mercury", fake(os.path.join(self.d, "mercury")))
        self.assertEqual(mv.local_version(self.proc), ("old", None))

    def test_gui_asks_the_modem_next_to_it(self):
        fake(os.path.join(self.d, "mercury"), "1.9.21")
        self.run_as(100, "mercury-ui", fake(os.path.join(self.d, "mercury-ui")))
        self.assertEqual(mv.local_version(self.proc), ("ok", "1.9.21"))

    def test_nothing_running(self):
        self.assertEqual(mv.local_version(self.proc), ("not-running", None))
        self.assertEqual(mv.local_version(os.path.join(self.d, "nope")), ("not-running", None))

    def test_mercury_connector_is_not_mercury(self):
        self.run_as(100, "mercury-connect", "/bin/sh")       # comm is cut to 15 characters
        self.assertEqual(mv.local_version(self.proc), ("not-running", None))


class Windows(unittest.TestCase):
    def test_finds_exe_paths_from_powershell(self):
        out = "C:\\Program Files\\Mercury\\mercury-ui.exe\r\n\r\n"
        with mock.patch.object(mv.sys, "platform", "win32"), mock.patch.object(mv, "_run", return_value=out):
            self.assertEqual(mv.running_mercury(), ["C:\\Program Files\\Mercury\\mercury-ui.exe"])
        with mock.patch.object(mv.sys, "platform", "win32"), mock.patch.object(mv, "_run", return_value=None):
            self.assertEqual(mv.running_mercury(), [])


class Compare(unittest.TestCase):
    def test_station_version_is_checked(self):
        self.assertEqual(mv.station_version({"mercury_version": "1.9.21"}), "1.9.21")
        for bad in ({"mercury_version": "1.9.21\n"}, {"mercury_version": "<b>"}, {"mercury_version": None},
                    {}, None, "x"):
            self.assertIsNone(mv.station_version(bad), repr(bad))

    def test_compatible(self):
        # Mercury's own table (1.9.26 release notes): groups connect within themselves only
        self.assertTrue(mv.compatible("1.9.21", "1.9.22"))
        self.assertTrue(mv.compatible("1.9.20", "1.9.24"))
        self.assertTrue(mv.compatible("1.9.25", "1.9.26"))
        self.assertTrue(mv.compatible("1.9.13", "1.9.13"))
        self.assertFalse(mv.compatible("1.9.24", "1.9.26"))        # the 1.9.25 break
        self.assertFalse(mv.compatible("1.9.26", "1.9.20"))
        self.assertFalse(mv.compatible("1.9.19", "1.9.20"))
        self.assertFalse(mv.compatible("1.9.22", "1.9.13"))
        self.assertFalse(mv.compatible("1.9.18", "1.9.19"))
        self.assertIsNone(mv.compatible("1.9.13", "1.9.17"))        # before the carousel: only an exact match
        self.assertTrue(mv.compatible("1.9.27", "1.9.27"))
        self.assertFalse(mv.compatible("1.9.27", "1.9.26"))        # 1.9.27 connects only to 1.9.27
        self.assertTrue(mv.compatible("1.9.28", "1.9.28"))
        self.assertFalse(mv.compatible("1.9.28", "1.9.27"))        # 1.9.28 refuses 1.9.21-1.9.27
        self.assertFalse(mv.compatible("1.9.26", "1.9.28"))
        self.assertIsNone(mv.compatible("1.9.29", "1.9.28"))        # newer than the table: can't say
        self.assertIsNone(mv.compatible("1.10.0", "1.9.22"))
        self.assertIsNone(mv.compatible("1.9.21", "junk"))

    def test_messages(self):
        self.assertIsNone(mv.compare(("ok", "1.9.21"), None))                     # no internet: say nothing
        self.assertEqual(mv.compare(("ok", "1.9.26"), "1.9.26", "AG7JC"),
                         ("match", "Mercury 1.9.26 \u2713 same as AG7JC"))
        self.assertEqual(mv.compare(("ok", "1.9.25"), "1.9.26", "AG7JC"),
                         ("match", "Mercury 1.9.25 \u2713 connects to AG7JC's 1.9.26"))
        # the one Zero Retries readers will hit: 1.9.20-1.9.24 calling a 1.9.26 station
        kind, text = mv.compare(("ok", "1.9.24"), "1.9.26", "AG7JC")
        self.assertEqual(kind, "mismatch")
        self.assertIn("You have Mercury 1.9.24; AG7JC runs 1.9.26. These don't connect.", text)
        self.assertIn("Install 1.9.25 or 1.9.26", text)
        kind, text = mv.compare(("ok", "1.9.26"), "1.9.22", "AG7JC")
        self.assertEqual(kind, "mismatch")
        self.assertIn("older Mercury", text)
        self.assertEqual(mv.compare(("ok", "1.9.22"), "1.9.21", "AG7JC")[0], "match")
        self.assertEqual(mv.compare(("ok", "1.9.13"), "1.9.21", "AG7JC")[0], "mismatch")
        # 1.9.27 connects only to 1.9.27, both ways
        kind, text = mv.compare(("ok", "1.9.27"), "1.9.26", "AG7JC")
        self.assertEqual(kind, "mismatch")
        self.assertIn("older Mercury: yours connects to 1.9.27 only", text)
        kind, text = mv.compare(("ok", "1.9.26"), "1.9.27", "AG7JC")
        self.assertEqual(kind, "mismatch")
        self.assertIn("Install 1.9.27.", text)
        kind, text = mv.compare(("ok", "1.9.27"), "1.9.28", "AG7JC")                        # AG7JC went to 1.9.28
        self.assertEqual(kind, "mismatch")
        self.assertIn("Install 1.9.28.", text)
        self.assertEqual(mv.compare(("ok", "1.9.28"), "1.9.28", "AG7JC")[0], "match")
        self.assertEqual(mv.compare(("ok", "1.9.29"), "1.9.28", "AG7JC")[0], "info")       # can't say
        kind, text = mv.compare(("old", None), "1.9.26", "AG7JC")
        self.assertEqual(kind, "mismatch")
        self.assertIn("1.9.25 or 1.9.26", text)
        self.assertIn("often don't connect", mv.compare(("ok", "1.9.13"), "1.9.17", "AG7JC")[1])
        self.assertEqual(mv.compare(("not-running", None), "1.9.21", "AG7JC")[0], "info")
        self.assertEqual(mv.compare(("unknown", None), "1.9.21", "AG7JC")[0], "info")

    def test_group_text(self):
        self.assertEqual(mv.group_text("1.9.26"), "1.9.25 or 1.9.26")
        self.assertEqual(mv.group_text("1.9.22"), "1.9.20 to 1.9.24")
        self.assertEqual(mv.group_text("1.9.19"), "1.9.19")
        self.assertEqual(mv.group_text("1.9.27"), "1.9.27")
        self.assertEqual(mv.group_text("1.9.28"), "1.9.28")
        self.assertIsNone(mv.group_text("1.9.29"))


if __name__ == "__main__":
    unittest.main()
