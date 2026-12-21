"""Strategy registry, definition lock and lifecycle status.

research/strategy_lock.json   {"id@version": fingerprint}. A strategy's rules may only change with a new
                              version; `check()` reports any definition whose fingerprint no longer matches.
research/strategy_status.json {"id": [{"date", "status", "reason", "evidence"}, ...]}: an append-only
                              history. Promotions need evidence (a report path); nothing is ever deleted.
"""

import datetime as _dt
import json
from pathlib import Path

from ..data.atomic import publish_text
from .base import STATUSES
from .futures_library import FUTURES
from .library import ALL
from .options_library import OPTIONS

ROOT = Path(__file__).resolve().parent.parent.parent
LOCK = ROOT / "research" / "strategy_lock.json"
STATUS = ROOT / "research" / "strategy_status.json"
TRANSITIONS = {
    None: {"RESEARCH"},
    "RESEARCH": {"BACKTESTED", "REJECTED"},
    "BACKTESTED": {"VALIDATION", "REJECTED"},
    "VALIDATION": {"PAPER_APPROVED", "REJECTED"},
    "PAPER_APPROVED": {"PAPER_ACTIVE", "SUSPENDED", "REJECTED"},
    "PAPER_ACTIVE": {"SUSPENDED", "REJECTED"},
    "SUSPENDED": {"PAPER_ACTIVE", "REJECTED"},
    "REJECTED": {"RESEARCH"},                 # only as a NEW version with changed rules (checked below)
}
NEEDS_EVIDENCE = {"BACKTESTED", "VALIDATION", "PAPER_APPROVED", "PAPER_ACTIVE", "REJECTED"}


class RegistryError(ValueError):
    pass


REGISTRY = {}
from .momentum_v2 import MOMENTUM_V2  # noqa: E402  (fix plan B9)
for _cls in ALL + FUTURES + OPTIONS + MOMENTUM_V2:
    _k = _cls.DEFINITION.key()
    if _k in REGISTRY:
        raise RegistryError("duplicate strategy %s" % _k)
    REGISTRY[_k] = _cls


def keys():
    return sorted(REGISTRY)


def get(strategy_id, version=None):
    """A strategy instance; the highest version when none is given."""
    cands = [k for k in REGISTRY if k.split("@")[0] == strategy_id and (version is None or k.split("@")[1] == version)]
    if not cands:
        raise RegistryError("no strategy %s%s" % (strategy_id, "@" + version if version else ""))
    return REGISTRY[sorted(cands, key=lambda k: int(k.split("@")[1]))[-1]]()


def latest():
    return [get(sid) for sid in sorted({key.split("@", 1)[0] for key in REGISTRY})]


def _read(path):
    path = Path(path)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def _write(path, doc):
    publish_text(path, json.dumps(doc, indent=1, sort_keys=True) + "\n")


def check(lock_path=LOCK):
    """-> list of problems: rules changed without a version bump, unlocked definitions, vanished ones."""
    lock = _read(lock_path)
    out = []
    for k, cls in REGISTRY.items():
        fp = cls.DEFINITION.fingerprint()
        if k not in lock:
            out.append("%s is not in the lock file (run: python -m india_quant.strategy lock)" % k)
        elif lock[k] != fp:
            out.append("%s rules changed without a new version (fingerprint %s..., locked %s...)" % (k, fp[:10],
                                                                                                  lock[k][:10]))
    for k in lock:
        if k not in REGISTRY:
            out.append("%s is locked but no longer defined: a tested strategy must not disappear" % k)
    return out


def lock(lock_path=LOCK):
    """Add new id@version fingerprints. Refuses to overwrite an existing one: bump the version instead."""
    doc = _read(lock_path)
    added = []
    for k, cls in sorted(REGISTRY.items()):
        fp = cls.DEFINITION.fingerprint()
        if k in doc and doc[k] != fp:
            raise RegistryError("%s is locked with different rules: give the change a new version" % k)
        if k not in doc:
            doc[k] = fp
            added.append(k)
    _write(lock_path, doc)
    return added


def history(strategy_id, status_path=STATUS):
    return _read(status_path).get(strategy_id, [])


def status(strategy_id, status_path=STATUS):
    h = history(strategy_id, status_path)
    return h[-1]["status"] if h else None


def status_for(definition, status_path=STATUS):
    """Use a lifecycle record only for the strategy version it reviews."""
    records = history(definition.id, status_path)
    if not records or str(records[-1].get("version")) != str(definition.version):
        return None
    current = records[-1]
    if current["status"] in ("PAPER_APPROVED", "PAPER_ACTIVE") and current.get("fingerprint") != definition.fingerprint():
        return None
    return current["status"]


def execution_status(strategy_id):
    try:
        definition = get(strategy_id).definition
    except RegistryError:
        return None
    return status_for(definition)


def set_status(strategy_id, new, reason, evidence=None, date=None, version=None, status_path=STATUS):
    """Append a status change after checking the transition. -> the new entry."""
    if new not in STATUSES:
        raise RegistryError("unknown status %r" % new)
    if not any(k.split("@")[0] == strategy_id for k in REGISTRY):
        raise RegistryError("no strategy %s" % strategy_id)
    definition = get(strategy_id, version).definition
    doc = _read(status_path)
    h = doc.setdefault(strategy_id, [])
    previous = next((row for row in reversed(h) if str(row.get("version")) == definition.version), None)
    cur = previous["status"] if previous else None
    if new not in TRANSITIONS[cur]:
        raise RegistryError("%s: %s -> %s is not an allowed transition" % (strategy_id, cur, new))
    if new in NEEDS_EVIDENCE and not evidence:
        raise RegistryError("%s: %s needs evidence (a report path)" % (strategy_id, new))
    if cur == "REJECTED" and new == "RESEARCH":
        raise RegistryError("%s: a rejected strategy returns to RESEARCH only as a new version" % strategy_id)
    if not reason:
        raise RegistryError("a status change needs a reason")
    entry = {"date": (date or _dt.date.today()).isoformat() if not isinstance(date, str) else date, "status": new,
             "reason": reason, "evidence": evidence, "version": definition.version,
             "fingerprint": definition.fingerprint()}
    h.append(entry)
    _write(status_path, doc)
    return entry
