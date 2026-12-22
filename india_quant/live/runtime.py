"""Unattended-run support for the daily command: a process lock, a run record and a log that captures everything printed.

The lock is a file created exclusively (O_CREAT | O_EXCL) holding the owner's pid and that process's creation time. A
lock is stale only when no live process has that pid AND that creation time, so a reused pid never breaks a live run's
lock, and a dead run's lock never blocks forever. A stale lock is moved aside, never deleted silently.

Liveness never uses os.kill(pid, 0): on Windows that call terminates the process.
"""

import contextlib
import datetime as _dt
import json
import os
import platform
import sys
from pathlib import Path

from ..data.atomic import publish_text


class LockHeld(RuntimeError):
    pass


def _process_started(pid):
    """Creation time of a live process as an opaque number, or None if no such process is running."""
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes
        k32 = ctypes.windll.kernel32
        h = k32.OpenProcess(0x1000, False, pid)            # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            # Access denied is not evidence that another process is dead.
            return None if k32.GetLastError() == 87 else -1  # ERROR_INVALID_PARAMETER: absent PID
        try:
            code = wintypes.DWORD()
            if not k32.GetExitCodeProcess(h, ctypes.byref(code)):
                return -1
            if code.value != 259:     # STILL_ACTIVE
                return None
            c, e, kt, ut = (wintypes.FILETIME() for _ in range(4))
            if not k32.GetProcessTimes(h, ctypes.byref(c), ctypes.byref(e), ctypes.byref(kt), ctypes.byref(ut)):
                return -1
            return (c.dwHighDateTime << 32) | c.dwLowDateTime
        finally:
            k32.CloseHandle(h)
    try:
        os.kill(pid, 0)                                   # POSIX: signal 0 only checks
    except ProcessLookupError:
        return None
    except PermissionError:
        pass
    try:
        with open("/proc/%d/stat" % pid) as fh:
            return int(fh.read().rsplit(")", 1)[1].split()[19])
    except OSError:
        return -1                                         # alive, start time unknown


class RunLock:
    def __init__(self, path):
        self.path = Path(path)
        self.held = False

    def _write_new(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(str(self.path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump({"pid": os.getpid(), "started": _process_started(os.getpid()), "host": platform.node(),
                       "at": _dt.datetime.now(_dt.timezone.utc).isoformat()}, fh)

    def acquire(self):
        """-> None, or raise LockHeld with the holder. A stale lock is moved to <name>.stale-<time> and taken over."""
        try:
            self._write_new()
            self.held = True
            return None
        except FileExistsError:
            pass
        try:
            info = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            # An exclusive creator may still be writing its JSON. Fail closed rather than stealing its lock.
            raise LockHeld("cannot verify the existing lock owner: %s" % exc) from exc
        pid = info.get("pid") if isinstance(info, dict) else None
        if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
            raise LockHeld("cannot verify the existing lock owner: invalid PID")
        if pid is not None and info.get("host", platform.node()) == platform.node():
            alive = _process_started(pid)
            if alive is not None and (info.get("started") in (None, alive) or alive == -1):
                raise LockHeld("another daily run is active: pid %s since %s" % (pid, info.get("at")))
        elif pid is not None:
            raise LockHeld("lock held by another host: %s" % info)
        stale = self.path.with_name("%s.stale-%s" % (self.path.name, _dt.datetime.now(_dt.timezone.utc).strftime("%Y%m%dT%H%M%S%f")))
        os.replace(self.path, stale)
        self._write_new()
        self.held = True
        return str(stale)

    def release(self):
        if self.held and self.path.exists():
            self.path.unlink()
        self.held = False


class _Tee:
    """Writes to every stream; a plain object, so nothing flushes it after its log file is closed."""

    def __init__(self, *streams):
        self.streams = streams

    def write(self, s):
        for st in self.streams:
            st.write(s)
            st.flush()
        return len(s)

    def flush(self):
        for st in self.streams:
            if not getattr(st, "closed", False):
                st.flush()


@contextlib.contextmanager
def captured(log_path):
    """Everything printed during the block also goes to log_path."""
    Path(log_path).parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a", encoding="utf-8") as fh:
        tee = _Tee(sys.stdout, fh)
        with contextlib.redirect_stdout(tee):
            yield


def new_run_id(now=None):
    now = now or _dt.datetime.now(_dt.timezone.utc)
    return "%s-%d" % (now.strftime("%Y%m%dT%H%M%SZ"), os.getpid())


def record_run(folder, rec):
    """The run record: runs/<id>.json (atomic) and one line appended to runs.jsonl."""
    folder = Path(folder)
    publish_text(folder / "runs" / ("%s.json" % rec["run_id"]), json.dumps(rec, indent=1, default=str))
    with open(folder / "runs.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, default=str) + "\n")
