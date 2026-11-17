"""The code freeze: a manifest of every strategy, execution and configuration file's SHA-256.

    python -m india_quant.ops freeze            write <ops home>/freeze.json (do this once the code is final)
    python -m india_quant.ops freeze --check    has anything changed since?

The working tree is not committed, so a Git commit cannot pin it; this manifest does. The supervisor checks it when a
session starts and again when it closes, records both results, and the session report says whether the code that ran
is the frozen code and whether it changed during the session. It is evidence, not a lock: nothing prevents an edit,
but an edit cannot go unnoticed.
"""

import datetime as _dt
import hashlib
import json
import subprocess
from pathlib import Path

from . import REPO, homes

PATTERNS = ("india_quant/**/*.py", "india_quant/**/*.html", "config/**/*.json", "research/protocol_lock.json",
            "research/strategy_lock.json", "research/strategy_status.json", "scripts/*.ps1")


def tree(root=REPO):
    out = {}
    for pat in PATTERNS:
        for p in sorted(Path(root).glob(pat)):
            if p.is_file() and "__pycache__" not in p.parts:
                out[p.relative_to(root).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def digest(files):
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def _git(root):
    try:
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(root), capture_output=True, text=True, timeout=20).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain"], cwd=str(root), capture_output=True, text=True, timeout=20).stdout
        return head, sorted(x[3:] for x in dirty.splitlines())
    except Exception:
        return None, None


def write(h=None, root=REPO, now=None):
    h = h or homes()
    files = tree(root)
    head, dirty = _git(root)
    doc = {"frozen_at": (now or _dt.datetime.now(_dt.timezone.utc)).isoformat(), "git_head": head, "uncommitted": dirty,
           "files": files, "count": len(files), "digest": digest(files)}
    h["ops"].mkdir(parents=True, exist_ok=True)
    p = h["ops"] / "freeze.json"
    p.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    return p


def check(h=None, root=REPO):
    """-> {"frozen": bool, "clean": bool, "digest", "frozen_digest", "changed", "added", "removed"}."""
    h = h or homes()
    p = h["ops"] / "freeze.json"
    now = tree(root)
    if not p.exists():
        return {"frozen": False, "clean": False, "digest": digest(now), "frozen_digest": None, "changed": [], "added": [],
                "removed": [], "note": "no freeze manifest: run python -m india_quant.ops freeze"}
    was = json.loads(p.read_text(encoding="utf-8"))
    old = was["files"]
    changed = sorted(k for k in now if k in old and now[k] != old[k])
    added = sorted(k for k in now if k not in old)
    removed = sorted(k for k in old if k not in now)
    return {"frozen": True, "clean": not (changed or added or removed), "digest": digest(now), "frozen_digest": was["digest"],
            "frozen_at": was["frozen_at"], "files": len(now), "changed": changed, "added": added, "removed": removed}


def text(r):
    if not r["frozen"]:
        return "NOT FROZEN: %s" % r.get("note")
    if r["clean"]:
        return "FROZEN AND UNCHANGED: %d files, digest %s (frozen %s)" % (r["files"], r["digest"][:16], r["frozen_at"])
    return "CHANGED SINCE THE FREEZE (%s): changed %s; added %s; removed %s" % (r["frozen_at"], r["changed"], r["added"], r["removed"])
