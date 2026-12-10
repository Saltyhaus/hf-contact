"""
Which Mercury is running on this computer, and does it match the station's?

Different Mercury versions can hear each other's calls without ever
connecting (1.9.13 and 1.9.21 don't), so before you call, the app compares
your Mercury with the version the station publishes in its live status
(hf-contact.json, "mercury_version").

Mercury's TNC port can't tell us: it answers VERSION with a fixed
"VARA version 4.9.0" so Winlink apps accept it. So we ask the Mercury
program itself, `mercury -V` (1.9.21 and newer). An older build doesn't
know -V and prints its usage instead, which tells us it's older.

Never blocks anything: no internet, no Mercury running, or anything
unexpected just means no check.
"""
import os
import re
import subprocess
import sys

VERSION_RE = re.compile(r"Mercury Version (\d{1,3}\.\d{1,3}\.\d{1,3})")
PLAIN_RE = re.compile(r"\d{1,3}\.\d{1,3}\.\d{1,3}")
RELEASES_URL = "https://github.com/Rhizomatica/mercury/releases"
NAMES = ("mercury", "mercury-ui")            # the modem, and the GUI that has the modem built in
_NO_WINDOW = 0x08000000                       # Windows: don't flash a console


def _run(cmd, timeout=6):
    kw = {"creationflags": _NO_WINDOW} if sys.platform == "win32" else {}
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           stdin=subprocess.DEVNULL, **kw)
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return None
    return (r.stdout or "") + (r.stderr or "")


def running_mercury(proc="/proc"):
    """Paths of the Mercury programs running now (modem or GUI)."""
    if sys.platform == "win32":
        out = _run(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                    "Get-Process -Name mercury,mercury-ui -ErrorAction SilentlyContinue | "
                    "ForEach-Object { $_.Path }"], timeout=15)
        return [l.strip() for l in (out or "").splitlines() if l.strip().lower().endswith(".exe")]
    found = []
    try:
        pids = [p for p in os.listdir(proc) if p.isdigit()]
    except OSError:
        return found
    for pid in pids:
        try:
            with open(os.path.join(proc, pid, "comm")) as f:
                if f.read().strip() not in NAMES:
                    continue
            found.append(os.readlink(os.path.join(proc, pid, "exe")).replace(" (deleted)", ""))
        except OSError:
            continue
    return found


def _modem_binary(path):
    """The GUI can't answer -V; the modem next to it (same install) can."""
    folder, name = os.path.split(path)
    if name.lower().startswith("mercury-ui"):
        sibling = os.path.join(folder, "mercury.exe" if name.lower().endswith(".exe") else "mercury")
        return sibling if os.path.isfile(sibling) else None
    return path


def ask_version(binary):
    """("ok", "1.9.21"), ("old", None) if it ran but doesn't know -V, or (None, None)."""
    out = _run([binary, "-V"])
    if out is None:
        return None, None
    m = VERSION_RE.search(out)
    return ("ok", m.group(1)) if m else ("old", None)


def local_version(proc="/proc"):
    """("ok", version) / ("old", None) / ("not-running", None) / ("unknown", None)."""
    paths = running_mercury(proc)
    if not paths:
        return "not-running", None
    result = ("unknown", None)
    for p in paths:
        binary = _modem_binary(p)
        if not binary:
            continue
        state, version = ask_version(binary)
        if state == "ok":
            return state, version
        if state == "old":
            result = ("old", None)
    return result


def station_version(doc):
    v = doc.get("mercury_version") if isinstance(doc, dict) else None
    return v if isinstance(v, str) and PLAIN_RE.fullmatch(v) else None


# Which versions connect to each other, from Mercury's own table (README and
# docs/RELEASE-1.9.27.md): each group connects within itself and to nothing
# else, and the refusal is logged. 1.9.27 connects only to 1.9.27, and 1.9.28
# refuses 1.9.21-1.9.27 both ways (1.9.28 also can't tell itself from 1.9.20:
# never pair those two).
# A version newer than this table: can't say (each release's notes say which
# versions it connects to). The oldest group gets an exact match only: versions
# before the carousel that differ often didn't connect in practice.
GROUPS = [((1, 9, 28), (1, 9, 28)),
          ((1, 9, 27), (1, 9, 27)),
          ((1, 9, 25), (1, 9, 26)),
          ((1, 9, 20), (1, 9, 24)),
          ((1, 9, 19), (1, 9, 19)),
          ((1, 9, 18), (1, 9, 18)),
          ((0, 0, 0), (1, 9, 17))]
OLDEST = len(GROUPS) - 1
COMPAT_FROM = GROUPS[0][0]            # the newest group's first version
RULE = ("Mercury versions connect only within their group: 1.9.28 only to 1.9.28, 1.9.27 only to 1.9.27, "
        "1.9.25-1.9.26, "
        "or 1.9.20-1.9.24 (and older ones mostly only to the same version).")


def parse(v):
    m = PLAIN_RE.fullmatch(v or "")
    return tuple(int(x) for x in v.split(".")) if m else None


def group(v):
    """Index into GROUPS, or None (newer than the table, or not a version)."""
    t = parse(v) if isinstance(v, str) else v
    if not t:
        return None
    for i, (lo, hi) in enumerate(GROUPS):
        if lo <= t <= hi:
            return i
    return None


def group_text(v):
    """'1.9.25 or 1.9.26' -- the versions v connects to -- or None."""
    g = group(v)
    if g is None:
        return None
    lo, hi = (".".join(map(str, x)) for x in GROUPS[g])
    if g == OLDEST:
        return f"the same version ({v})"
    if lo == hi:
        return lo
    return f"{lo} to {hi}" if GROUPS[g][1][2] - GROUPS[g][0][2] > 1 else f"{lo} or {hi}"


def compatible(a, b):
    """True (they connect), False (they don't), or None (can't say: a version
    newer than the table, or two different ones from before the carousel)."""
    ta, tb = parse(a), parse(b)
    if not ta or not tb:
        return None
    if ta == tb:
        return True
    ga, gb = group(ta), group(tb)
    if ga is None or gb is None:
        return None
    if ga == gb:
        return None if ga == OLDEST else True
    return False


def compare(local, station, call="The station"):
    """(kind, text) for the app, or None when there's nothing to say.
    kind: match / mismatch / info. local is a local_version() result."""
    if not station:
        return None                                     # no internet, or the station doesn't publish it
    state, mine = local
    if state == "ok":
        ok = compatible(mine, station)
        if ok and mine == station:
            return "match", f"Mercury {mine} \u2713 same as {call}"
        if ok:
            return "match", f"Mercury {mine} \u2713 connects to {call}'s {station}"
        if ok is False:
            if parse(station) > parse(mine):
                fix = f"Install {group_text(station)}."
            else:
                fix = f"{call} runs an older Mercury: yours connects to {group_text(mine)} only."
            return "mismatch", f"You have Mercury {mine}; {call} runs {station}. These don't connect. {fix}"
        if group(mine) is None or group(station) is None:
            return "info", (f"You have Mercury {mine}; {call} runs {station}. Whether they connect isn't known "
                            f"here yet -- Mercury's release notes say which versions each one connects to.")
        return "mismatch", (f"You have Mercury {mine}; {call} runs {station}. Older versions that differ "
                            f"often don't connect: install {station} to be sure.")
    if state == "old":
        # older than 1.9.21 (it doesn't report a version)
        need = group_text(station)
        if group(station) is not None and group(station) < OLDEST - 2:
            return "mismatch", (f"Your Mercury is older than 1.9.21 (it doesn't report a version); {call} runs "
                                f"{station}, which connects to {need} only: install one of those.")
        return "mismatch", (f"Your Mercury is older than 1.9.21 (it doesn't report a version); {call} runs "
                            f"{station}. Older versions that differ often don't connect.")
    if state == "not-running":
        return "info", f"{call} runs Mercury {station}. Start Mercury and yours is checked too."
    return "info", f"{call} runs Mercury {station}; {RULE}"


def reminder(local, call="the station"):
    """For a station that doesn't publish its version: what we know about
    ours, and the rule that matters."""
    state, mine = local
    if state == "ok":
        g = group(mine)
        if g is None:
            return f"Your Mercury is {mine}. Make sure {call} runs a version that connects to it."
        if g == OLDEST:
            return (f"Your Mercury is {mine}, from before 1.9.18: it only connects to stations on the same "
                    f"version. Most now run 1.9.20 or newer.")
        return f"Your Mercury is {mine}. It connects only to {group_text(mine)}: check {call} runs one of those."
    if state == "old":
        return f"Your Mercury is older than 1.9.21. {RULE}"
    return f"Make sure you and {call} run compatible Mercury versions: {RULE}"
