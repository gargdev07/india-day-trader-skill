"""The experiment registry: every research run, appended to research/experiments.jsonl.

One JSON record per line, hash-chained: each record stores the sha256 of the one before and
its own sha256 over its content, so an edited or deleted record breaks verify(). Records are
never rewritten. A holdout run is recorded BEFORE its result is computed ("holdout_opened"),
so a crash or an unwelcome answer cannot be quietly retried.

Git keeps the file's history; a JSONL file is chosen over SQLite so that every new record is
a readable line in a commit diff.
"""

import datetime as _dt
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
PATH = ROOT / "research" / "experiments.jsonl"
GENESIS = "0" * 64
# files the research runner itself writes; they do not make a run "uncommitted"
OWN_FILES = ("research/experiments.jsonl", "research/strategy_status.json", "research/LEADERBOARD.md",
             "research/reports/", "research/tester_validation/results.json", "research/tester_validation/experiments.jsonl",
             "research/tester_validation/lookahead_", "research/tester_validation/engine_repair_results.json",
             "research/tester_validation/survivorship_", "research/tester_validation/eq_gap_results.json", "research/tester_validation/eq_series_revision.json", "research/tester_validation/liquidity_revision.json",
             "research/tester_validation/cost_",
             "research/tester_validation/fill_")


class RegistryError(RuntimeError):
    pass


def _hash(rec):
    body = {k: v for k, v in rec.items() if k != "hash"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()


def read(path=PATH):
    path = Path(path)
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def verify(path=PATH):
    """-> list of problems (empty when the chain is intact)."""
    prev, out = GENESIS, []
    for n, r in enumerate(read(path), 1):
        if r.get("prev") != prev:
            out.append("record %d (%s): chain broken (prev does not match)" % (n, r.get("id")))
        if _hash(r) != r.get("hash"):
            out.append("record %d (%s): content changed after it was written" % (n, r.get("id")))
        if r.get("id") != "E%05d" % n:
            out.append("record %d: id %s out of sequence" % (n, r.get("id")))
        prev = r.get("hash")
    return out


def git_state(root=ROOT):
    """(commit, dirty) - dirty ignores the files the runner writes itself."""
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True,
                                check=True).stdout.strip()
        st = subprocess.run(["git", "status", "--porcelain"], cwd=root, capture_output=True, text=True,
                            check=True).stdout.splitlines()
    except (OSError, subprocess.CalledProcessError):
        return None, True
    dirty = [l for l in st if not any(l[3:].strip().strip('"').startswith(f) for f in OWN_FILES)]
    return commit, bool(dirty)


def append(kind, strategy, payload, path=PATH, now=None, git=None):
    """Append one record. -> the record (with its id)."""
    problems = verify(path)
    if problems:
        raise RegistryError("the experiment registry is damaged: %s" % "; ".join(problems))
    recs = read(path)
    commit, dirty = git if git is not None else git_state()
    rec = {"id": "E%05d" % (len(recs) + 1), "prev": recs[-1]["hash"] if recs else GENESIS,
           "at": (now or _dt.datetime.now(_dt.timezone.utc)).isoformat(), "kind": kind, "strategy": strategy,
           "git_commit": commit, "git_dirty": dirty}
    rec.update(payload)
    rec["hash"] = _hash(rec)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(rec, sort_keys=True, default=str) + "\n")
    return rec


def find(path=PATH, **match):
    return [r for r in read(path) if all(r.get(k) == v for k, v in match.items())]


def trials(strategy_id, path=PATH):
    """How many variants of a strategy have been run (for reporting the multiple-testing burden)."""
    return sum(r.get("variants", 1) for r in read(path) if (r.get("strategy") or "").split("@")[0] == strategy_id)
