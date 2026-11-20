"""Atomic publication of data files: stage, validate, then one os.replace.

A canonical file is either the old complete version or the new complete version, never a partial one: a crash while
staging leaves only a temporary file, which the next write replaces; a crash after staging leaves the old file in place.
os.replace is atomic on the same volume (POSIX rename; MoveFileEx with replace on Windows).
"""

import json
import os
import time
from pathlib import Path

REPLACE_TRIES = 25          # x REPLACE_PAUSE: about 2.5 s for a reader to let go of the file
REPLACE_PAUSE = 0.1


class PublishError(RuntimeError):
    pass


def _tmp(path):
    path = Path(path)
    return path.with_name(".%s.staging-%d" % (path.name, os.getpid()))


def publish_bytes(path, data, validate=None):
    """Write `data` to `path` atomically. validate(staged_path) may raise to refuse publication."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = _tmp(path)
    try:
        with open(tmp, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        if validate is not None:
            validate(tmp)
        replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()
    return path


def replace(src, dst, tries=None, pause=None, sleep=time.sleep):
    """os.replace, retried while Windows says the target is in use (another process is reading it: PermissionError,
    WinError 5 or 32). Still atomic: each try replaces the whole file or nothing. Raises after the last try."""
    tries = REPLACE_TRIES if tries is None else tries
    pause = REPLACE_PAUSE if pause is None else pause
    for i in range(tries):
        try:
            os.replace(src, dst)
            return
        except PermissionError:
            if i == tries - 1:
                raise
            sleep(pause)


def read_json(path, tries=5, pause=0.05, sleep=time.sleep):
    """json.loads of a status file another process rewrites with replace(). On Windows a read that meets the replace
    fails with PermissionError: retried. A file that does not exist is None at once (nothing is being replaced).
    -> the document, or None (live session 20 Nov 2026: one failed read stopped the main book's follower twice and
    showed "login needed" for 10 s)."""
    for i in range(tries):
        try:
            return json.loads(Path(path).read_text(encoding="utf-8"))
        except FileNotFoundError:
            return None
        except (OSError, ValueError):
            if i == tries - 1:
                return None
            sleep(pause)


def publish_text(path, text, validate=None):
    return publish_bytes(path, text.encode("utf-8"), validate)


def publish_parquet(table, path, **kw):
    """pq.write_table, staged and checked (row count read back) before it replaces the canonical file."""
    import pyarrow.parquet as pq
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = _tmp(path)
    try:
        pq.write_table(table, tmp, **kw)
        n = pq.read_metadata(tmp).num_rows
        if n != table.num_rows:
            raise PublishError("%s: staged %d rows, expected %d" % (path.name, n, table.num_rows))
        replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()
    return path


def clean_staging(folder):
    """Remove staging files a crashed run left behind. -> how many."""
    n = 0
    for p in Path(folder).rglob(".*.staging-*"):
        try:
            p.unlink()
            n += 1
        except OSError:
            pass
    return n
