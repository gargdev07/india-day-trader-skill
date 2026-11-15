"""The feed journal: an append-only record of exactly what a market-data socket delivered, for replay and audit.

    <home>/<YYYY-MM-DD>/frames-<HHMMSS>-<pid>.jsonl     one file per recorder run (never appended to by another run)

One JSON line per entry, in receive order:
    {"n": seq, "t": recv_ns, "k": "b", "d": "<base64 of the binary frame>"}        a market-data frame, as received
    {"n": seq, "t": recv_ns, "k": "t", "d": {...}}                                 a received text frame (parsed)
    {"n": seq, "t": recv_ns, "k": "x", "d": "<sent control message>"}              a subscribe / unsubscribe / snapshot
    {"n": seq, "t": recv_ns, "k": "s", "d": {"state": ..., "detail": ...}}         a feed lifecycle event
The raw frames are the record of truth: ticks are decoded from them (report), so a decoder fix re-reads every recorded
session. Authentication messages are never written (they carry the session id); only the dividers of an auth reply are.

Each line is flushed when written and the file is fsynced at least every `sync_seconds`: a crash loses at most that
window, and leaves at most one partial last line, which the reader reports and skips (never a partial line mid-file).
"""

import base64
import datetime as _dt
import json
import os
import time
from pathlib import Path

from .. import calendar as cal

BINARY, TEXT, SENT, STATUS = "b", "t", "x", "s"


class JournalError(RuntimeError):
    pass


class JournalWriter:
    def __init__(self, home, day=None, sync_seconds=1.0, clock_ns=time.time_ns):
        self.clock_ns = clock_ns
        day = day or _dt.datetime.fromtimestamp(clock_ns() / 1e9, cal.ist()).date()
        self.dir = Path(home) / day.isoformat()
        self.dir.mkdir(parents=True, exist_ok=True)
        stamp = _dt.datetime.fromtimestamp(clock_ns() / 1e9, cal.ist()).strftime("%H%M%S")
        self.path = self.dir / ("frames-%s-%d.jsonl" % (stamp, os.getpid()))
        n = 1
        while self.path.exists():                       # never reuse another run's file
            self.path = self.dir / ("frames-%s-%d-%d.jsonl" % (stamp, os.getpid(), n))
            n += 1
        self.fh = open(self.path, "a", encoding="utf-8", newline="\n")
        self.seq = 0
        self.sync_seconds = sync_seconds
        self._last_sync = time.monotonic()

    def write(self, kind, recv_ns, data):
        if self.fh is None:
            raise JournalError("journal closed")
        if kind == BINARY:
            data = base64.b64encode(bytes(data)).decode("ascii")
        self.seq += 1
        self.fh.write(json.dumps({"n": self.seq, "t": int(recv_ns), "k": kind, "d": data}, separators=(",", ":")) + "\n")
        self.fh.flush()
        if time.monotonic() - self._last_sync >= self.sync_seconds:
            os.fsync(self.fh.fileno())
            self._last_sync = time.monotonic()
        return self.seq

    def close(self):
        if self.fh is not None:
            self.fh.flush()
            os.fsync(self.fh.fileno())
            self.fh.close()
            self.fh = None


def day_files(home, day):
    d = Path(home) / (day.isoformat() if hasattr(day, "isoformat") else str(day))
    return sorted(d.glob("frames-*.jsonl")) if d.exists() else []


def scan(path, problems):
    """Yield the entries of one journal file, one at a time (a day's file can be hundreds of MB: it is never loaded
    whole). Binary frames come back as bytes. A partial LAST line (a crash while writing) is added to `problems` and
    skipped; an unreadable line anywhere else is a problem too, never silently dropped."""
    def parse(line):
        e = json.loads(line)
        if e.get("k") == BINARY:
            e["d"] = base64.b64decode(e["d"])
        return e

    with open(path, "r", encoding="utf-8") as fh:
        held, n = None, 0                      # one line behind, so the last line is known to be the last
        for line in fh:
            line = line.rstrip("\n")
            if held is not None:
                n += 1
                try:
                    yield parse(held)
                except (ValueError, KeyError, TypeError) as err:
                    problems.append("%s: line %d unreadable (%s)" % (Path(path).name, n, err))
            held = line
        if held:
            try:
                yield parse(held)
            except (ValueError, KeyError, TypeError) as err:
                problems.append("%s: last line (partial write) unreadable (%s)" % (Path(path).name, err))


def read(path):
    """-> (entries, problems): scan(), collected (small files and tests)."""
    problems = []
    return list(scan(path, problems)), problems
