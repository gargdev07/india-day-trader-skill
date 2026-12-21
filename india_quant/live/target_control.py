"""Persistent manual entry pause for the isolated monthly paper book.

This never places, modifies, cancels or resumes a broker order. Existing
simulated sells and accounting may continue. It does not cancel an already
accepted simulated intent and cannot reset risk suspensions.
"""
import datetime as dt
import json
import threading
from pathlib import Path
from ..data.atomic import publish_text
from .. import calendar as cal

_LOCK = threading.Lock()

def path(root):
    return Path(root) / "live" / "target_shadow" / "entry_control.json"

def status(root):
    try:
        record = json.loads(path(root).read_text(encoding="utf-8"))
        if type(record.get("paused")) is not bool or not record.get("reason") or not record.get("at"):
            raise ValueError("invalid manual entry control")
        return record
    except FileNotFoundError:
        return {"paused":False, "reason":"No manual pause recorded", "at":None}
    except (OSError, ValueError, TypeError, AttributeError):
        return {"paused":True, "reason":"Unreadable or invalid monthly entry control; fail closed", "at":None}

def set_pause(root, paused, reason):
    if type(paused) is not bool or not isinstance(reason,str) or not reason.strip():
        raise ValueError("a written reason is required")
    record={"paused":paused,"reason":reason.strip()[:200],"at":dt.datetime.now(cal.ist()).isoformat()}
    with _LOCK:
        publish_text(path(root),json.dumps(record,indent=2))
    return record

def entry_gate(root, delegate, symbol, sid, now):
    state=status(root)
    if state["paused"]:
        return False, ["monthly_manual_entry_pause"], {"manual_entry_control":state}
    return delegate(symbol,sid,now)
