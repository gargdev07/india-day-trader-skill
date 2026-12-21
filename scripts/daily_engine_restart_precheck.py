"""Pre-checks for restarting the daily paper engine. READ ONLY on the live home: it stops, starts and changes nothing there.

    python scripts/daily_engine_restart_precheck.py

1. process and heartbeat           2. pending commands and events in the inbox
3. a consistent backup of both ledgers (SQLite's online backup, safe while the engine runs), into
   ../backups/paper_engine-<time>/, then the hash chain of each backup verified
4. actual paper positions and working orders; shadow positions and pending entries
5. loader compatibility, ON THE BACKUP COPY ONLY: the new code's ShadowEvaluator opens the copied shadow ledger, every
   open and pending position maps to a loaded strategy, and no existing key changes meaning
6. the scheduled task's definition (its hash, to compare after the restart)
-> ../backups/paper_engine-<time>/precheck.json and the verdict.
"""

import datetime as dt
import hashlib
import json
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
HOME = REPO.parent / "paper_engine"
DATA = REPO.parent / "qdata"
TASK = "INDIA QUANT daily forward run"


def backup(src, dst):
    a = sqlite3.connect(src.resolve().as_uri() + "?mode=ro", uri=True, timeout=30)
    b = sqlite3.connect(str(dst))
    try:
        a.backup(b)
    finally:
        a.close()
        b.close()
    return hashlib.sha256(dst.read_bytes()).hexdigest()


def main():
    from india_quant.engine import service as SV
    from india_quant.engine import shadow as ESH
    from india_quant.engine.engine import load_config
    from india_quant.live import runtime as RT
    from india_quant.paper.ledger import Ledger

    stamp = dt.datetime.now().strftime("%Y%m%dT%H%M%S")
    out = REPO.parent / "backups" / ("paper_engine-%s" % stamp)
    (out / "shadow").mkdir(parents=True)
    R, ok = {"at": dt.datetime.now().astimezone().isoformat(), "home": str(HOME), "backup": str(out)}, []

    def check(name, passed, detail):
        ok.append(bool(passed))
        R[name] = {"pass": bool(passed), "detail": detail}
        print("%-5s %-34s %s" % ("PASS" if passed else "FAIL", name, json.dumps(detail, default=str)[:230]))

    # 1 process
    st = json.loads((HOME / "engine_status.json").read_text(encoding="utf-8"))
    holder = SV.lock_holder(HOME)
    age = (dt.datetime.now().astimezone() - dt.datetime.fromisoformat(st["heartbeat_at"])).total_seconds()
    check("1 process", holder is not None and holder["pid"] == st["pid"] and age < 1500,
          {"pid": st["pid"], "lock_holder": (holder or {}).get("pid"), "state": st["state"], "mode": st["mode"],
           "heartbeat_age_s": round(age), "kill_switch": st.get("kill_switch"), "ledger_events": st.get("ledger_events")})

    # 2 inbox
    ctl = sorted(p.name for p in (HOME / "inbox" / "control").glob("*.json")) if (HOME / "inbox" / "control").exists() else []
    evs = sorted(p.name for p in (HOME / "inbox" / "events").glob("*.json")) if (HOME / "inbox" / "events").exists() else []
    check("2 nothing pending in the inbox", not ctl and not evs, {"control": ctl, "events": evs})

    # 3 backups and their chains
    sums = {}
    for rel in ("ledger.sqlite", "shadow/shadow_ledger.sqlite"):
        sums[rel] = backup(HOME / rel, out / rel)
    for name in ("engine_status.json", "monitor.json"):
        if (HOME / name).exists():
            shutil.copy2(HOME / name, out / name)
    if (HOME / "shadow" / "reports").exists():
        shutil.copytree(HOME / "shadow" / "reports", out / "shadow" / "reports")
    for f in (HOME / "shadow").glob("warmup_*.parquet"):
        shutil.copy2(f, out / "shadow" / f.name)
    chains = {}
    for rel in sums:
        led = Ledger(out / rel)
        chains[rel] = {"events": led.seq, "problems": led.verify(), "sha256": sums[rel]}
        led.close()
    live_n = {}
    for rel in sums:
        con = sqlite3.connect((HOME / rel).resolve().as_uri() + "?mode=ro", uri=True)
        live_n[rel] = con.execute("select count(*) from events").fetchone()[0]
        con.close()
    check("3 backups complete, chains intact", all(not c["problems"] and c["events"] == live_n[r] for r, c in chains.items()),
          {"chains": chains, "live_event_counts": live_n})

    # 4 positions
    led = Ledger(out / "ledger.sqlite")
    kinds = {}
    for e in led.events():
        kinds[e["kind"]] = kinds.get(e["kind"], 0) + 1
    led.close()
    fills = kinds.get("fill", 0)
    check("4 actual paper book is flat", fills == 0, {"ledger_event_kinds": kinds, "fills": fills,
                                                       "note": "no approved strategy has ever traded: nothing to carry over"})

    # 5 loader compatibility on the COPY
    before = json.loads((out / "shadow" / "reports" / "latest.json").read_text(encoding="utf-8")) if (out / "shadow" / "reports" / "latest.json").exists() else {}
    ev = ESH.ShadowEvaluator(out, DATA, load_config())
    try:
        loaded = set(ev.strategies)
        open_keys, pend_keys = list(ev.state.open), list(ev.state.pending)
        orphan = sorted({k.split("|")[0] for k in open_keys + pend_keys} - loaded)
        old_keys = set(before.get("strategies") or {})
        v1 = {k: ev.strategies[k].definition.version for k in old_keys if k in ev.strategies}
        last = max(ev.state.sessions) if ev.state.sessions else None
        again = ev.evaluate(dt.date.fromisoformat(last)) if last else {}
        events_after = ev.ledger.seq
    finally:
        ev.close()
    check("5 loader compatibility (on the copy)",
          not orphan and old_keys <= loaded and all(v == "1" for v in v1.values())
          and len(open_keys) == before.get("open_shadow_positions", len(open_keys))
          and len(pend_keys) == before.get("pending_shadow_entries", len(pend_keys))
          and again.get("skipped") == "already evaluated" and events_after == chains["shadow/shadow_ledger.sqlite"]["events"],
          {"strategies_loaded": len(loaded), "new_keys": sorted(loaded - old_keys), "keys_kept_as_version_1": len(v1),
           "open_positions": len(open_keys), "pending_entries": len(pend_keys), "positions_without_a_strategy": orphan,
           "re_evaluating_last_session": again.get("skipped"), "ledger_events_unchanged": events_after})

    # 6 the scheduled task
    try:
        xml = subprocess.run(["schtasks", "/Query", "/TN", TASK, "/XML"], capture_output=True, text=True, timeout=30).stdout
        (out / "scheduled_task.xml").write_text(xml, encoding="utf-8")
        h = hashlib.sha256(xml.encode("utf-8")).hexdigest().upper()
        check("6 scheduled task recorded", "india_quant.live daily" in xml and "21:30" in xml, {"task": TASK, "sha256": h})
    except Exception as e:
        check("6 scheduled task recorded", False, {"error": str(e)})

    R["all_pass"] = all(ok)
    (out / "precheck.json").write_text(json.dumps(R, indent=1, default=str), encoding="utf-8")
    print("\n%s. Record: %s" % ("ALL PRE-CHECKS PASS" if all(ok) else "PRE-CHECKS FAILED: do not restart", out / "precheck.json"))
    return 0 if all(ok) else 1


if __name__ == "__main__":
    sys.exit(main())
