"""A complete simulated session, end to end, in its own folders (never a real home).

    python -m india_quant.ops simulate [--out DIR]

On the synthetic Kotak recording (intraday.fixtures: real binary frames, a crash and restart, a feed outage, a stale
burst, a breakout that fills, its protective exit) it runs, in order, exactly what a real session runs:

  A  the intraday acceptance demonstration (10 criteria: ticks, candles, signal, order, fill, exit, crash recovery,
     duplicates, reconciliation)                                                     intraday.demo
  B  the news demonstration (10 criteria: timestamps, entity mapping, duplicates, the news gate blocks entries,
     fail-closed on source failure, exits never blocked)                             news.demo
  C  the supervised session: the SUPERVISOR drives stand-in services through one session (the recorder's journals, the
     main paper book, the shadow book with all seven intraday strategies, news health), declares READY only on measured
     health, detects a dead service and restarts it, closes the session and writes the reports
  D  the kill switch through the control inbox: engaged, new entries refused, released
  E  the strategy registry: every catalog entry has an audit record with an explicit reason; the session report covers
     them all; the dashboard's state is built from the same persisted records and agrees with the ledger

Everything is synthetic and labelled so: it demonstrates the machinery, not a trading result.
"""

import datetime as _dt
import json
import logging
import os
import tempfile
from pathlib import Path

from .. import calendar as cal


def _homes(out):
    h = {k: out / k for k in ("ops", "daily", "intraday", "intraday_shadow", "feed", "news", "data", "history")}
    for p in h.values():
        p.mkdir(parents=True, exist_ok=True)
    return h


class _Proc:
    """A stand-in child process: `alive` until told otherwise."""
    def __init__(self, pid):
        self.pid, self.alive = pid, True

    def poll(self):
        return None if self.alive else 1


def run(out=None):
    from ..broker import journal as J
    from ..intraday import demo as ID
    from ..intraday import fixtures as FX
    from ..intraday import shadow_book as SB
    from ..news import demo as ND
    from . import dashboard as D
    from . import registry as R
    from . import report as RP
    from . import supervisor as SV

    out = Path(out or tempfile.mkdtemp(prefix="ops_simulation_"))
    out.mkdir(parents=True, exist_ok=True)
    previous = logging.root.manager.disable
    logging.disable(logging.CRITICAL)
    C = {}
    try:
        # ---------------- A, B: the two acceptance demonstrations
        a = ID.demonstrate(out / "A_intraday")
        C["A intraday paper lifecycle (10 criteria)"] = {"ok": bool(a["passed"]), "criteria": {k: v["ok"] for k, v in a["criteria"].items()}}
        b = ND.demonstrate(out / "B_news")
        C["B news to the decision layer (10 criteria)"] = {"ok": bool(b["passed"]), "criteria": {k: v["ok"] for k, v in b["criteria"].items()}}

        # ---------------- C: the supervised session
        h = _homes(out / "C_session")
        day = FX.DAY
        clock = {"now": FX.at(9, 59, 55)}
        state = {"spawned": [], "kill_news_once": True}

        def write_news(now):
            with open(h["news"] / "events.jsonl", "a", encoding="utf-8") as fh:
                for src in ("nse_announcements", "nse_board_meetings", "rbi_press", "sebi"):
                    fh.write(json.dumps({"seq": 0, "op": "health", "data": {
                        "source": src, "state": "ok", "mandatory": False, "errors": 0, "last_error": None,
                        "last_success_age_s": 0.0, "at": now.isoformat(), "items": 0, "new": 0}}) + "\n")

        def spawn(name, args, console=False):
            state["spawned"].append(name)
            p = _Proc(os.getpid())
            if name == "news":
                write_news(clock["now"])
            elif name == "live":                       # the recorder's journals, its status, and the main paper book
                paths = FX.write_recording(h["feed"])
                rt = ID.run(h["intraday"], h["feed"], paths)
                rt.write_telemetry()
                rt.close()
                (h["feed"] / str(day)).mkdir(parents=True, exist_ok=True)
                (h["feed"] / str(day) / "status.json").write_text(json.dumps({
                    "state": "recording", "pid": os.getpid(), "journal": paths[-1].name, "connected": True,
                    "written": FX.at(10, 0, 5).isoformat(), "reconnects": 1, "subscriptions": 2,
                    "stats": {"ticks": 0, "frames": 0, "decode_problems": 0}}), encoding="utf-8")
            elif name == "shadow":
                if J.day_files(h["feed"], day):
                    SB.run(h["intraday_shadow"], h["feed"], day, once=True, data_root=h["data"])
            elif name == "daily":
                (h["daily"] / "engine_status.json").write_text(json.dumps({
                    "pid": os.getpid(), "state": "running", "heartbeat_at": clock["now"].isoformat(), "kill_switch": None,
                    "stats": {}}), encoding="utf-8")
            return p

        times = [FX.at(9, 59, 55), FX.at(10, 0, 10), FX.at(10, 0, 20), FX.at(10, 0, 30), FX.at(10, 0, 40), FX.at(10, 1, 5)]
        seq = {"i": 0}
        sup = None

        def now():
            return clock["now"]

        def sleep(_s):
            # between polls: time moves; once, the news service "dies" so the supervisor has to notice and restart it
            seq["i"] = min(seq["i"] + 1, len(times) - 1)
            clock["now"] = times[seq["i"]]
            if seq["i"] >= 1:
                write_news(clock["now"]) if sup._running("news") else None
                st = h["feed"] / str(day) / "status.json"
                if st.exists():
                    d = json.loads(st.read_text(encoding="utf-8"))
                    d["written"] = clock["now"].isoformat()
                    st.write_text(json.dumps(d), encoding="utf-8")
            if seq["i"] == 2 and state["kill_news_once"]:
                state["kill_news_once"] = False
                sup.children["news"].alive = False

        sup = SV.Supervisor(h=h, until="10:01", clock=now, sleep=sleep, spawn=spawn, poll=0)
        sup.last_start = {}
        orig_ensure = sup.ensure

        def ensure(name, d, t):                        # the stand-ins restart at once (no 30 s back-off in a simulation)
            sup.last_start.pop(name, None)
            return orig_ensure(name, d, t)
        sup.ensure = ensure
        real_close = sup.close

        def close(d):
            for c in sup.children.values():
                c.alive = False
            return real_close(d)
        sup.close = close
        code = sup.run()
        events = [json.loads(x) for x in (h["ops"] / "events.jsonl").read_text(encoding="utf-8").splitlines()]
        whats = [e["what"] for e in events]
        status = json.loads((h["ops"] / "status.json").read_text(encoding="utf-8"))
        C["C1 supervisor starts every service and reaches READY on measured health"] = {
            "ok": code == 0 and {"daily", "news", "live", "shadow"} <= set(state["spawned"])
                  and any(w.startswith("READY") for w in whats),
            "spawned": state["spawned"], "states": [w for w in whats if w.startswith("state ")]}
        C["C2 a dead service is detected and restarted"] = {
            "ok": any("news died: restarted" in w for w in whats), "events": [w for w in whats if "died" in w]}
        C["C3 the session is closed and reported"] = {
            "ok": status.get("state") == "CLOSED" and (h["ops"] / "reports" / ("session-%s.md" % day)).exists(),
            "closing": status.get("closing")}
        before = SV.assess(FX.at(9, 5), _homes(out / "C_empty"))
        C["C4 no process, no READY: an empty home is WAITING_FOR_LOGIN with the reasons"] = {
            "ok": before["state"] == "WAITING_FOR_LOGIN" and not before["ready"] and len(before["reasons"]) >= 3,
            "reasons": before["reasons"][:3]}
        stale = SV.assess(FX.at(10, 20), h)
        C["C5 a stalled feed is detected (stale telemetry, ticks and candles)"] = {
            "ok": stale["state"] == "DEGRADED" and any("telemetry" in r or "stale" in r for r in stale["reasons"]),
            "reasons": stale["reasons"][:3]}

        # ---------------- D: the kill switch through the control inbox
        from ..engine import service as ES
        from ..intraday.runtime import InstrumentMaster, IntradayRuntime
        kh = out / "D_kill"
        paths = J.day_files(h["feed"], day)
        rt = IntradayRuntime(kh, InstrumentMaster.from_journal_home(h["feed"], day))
        rt.start(FX.at(9, 10))
        ES.send_control(kh, "kill", reason="simulation")
        rt.write_telemetry()
        killed = rt.engine.broker.state.kill_reason
        rt.replay(paths)
        rt.finish(rt.now, upto=rt.builder.market_time)
        t = rt.telemetry()
        ES.send_control(kh, "resume", reason="simulation release")
        rt.write_telemetry()
        released = rt.engine.broker.state.kill_reason
        rt.close()
        C["D kill switch: engaged before the open, no fill all session, then released"] = {
            "ok": bool(killed) and t["paper"]["fills"] == 0 and released is None,
            "kill_reason": killed, "fills": t["paper"]["fills"], "orders": t["paper"]["orders_total"]}

        # ---------------- E: registry, report, dashboard
        audit = R.collect(day, h)
        cat = R.catalog()
        C["E1 every strategy has an audit record with an explicit status"] = {
            "ok": len(audit["strategies"]) == len(cat) and all(r["evaluated"] or r["reason"] for r in audit["strategies"]),
            "strategies": len(cat), "evaluated": audit["totals"]["evaluated"],
            "by_venue": audit["totals"]["by_venue"]}
        doc = RP.build(day, h)
        C["E2 the session report covers the whole registry, shadow apart from actual"] = {
            "ok": len(doc["shadow_strategies"]) == len(cat) and "actual_paper" in doc
                  and len(doc["missing_evaluations"]) == audit["totals"]["not_evaluated"],
            "missing_evaluations": len(doc["missing_evaluations"])}
        s = D.state(day, h)
        json.dumps(s, default=str)
        led = R._events(h["intraday"] / "ledger.sqlite", str(day), ("engine_order_created",))
        fills = len(R._events(h["intraday"] / "ledger.sqlite", str(day), ("fill",)))
        C["E3 the dashboard shows the ledger's own numbers"] = {
            "ok": s["main_book"]["ran"] and len(s["main_book"]["orders"]) == len(led) and s["main_book"]["fills"] == fills
                  and fills > 0 and s["main_book"]["reconciliation"]["clean"] and len(s["audit"]["strategies"]) == len(cat),
            "orders_in_ledger": len(led), "fills_in_ledger": fills, "main_book_pnl": s["main_book"]["pnl"]}
    finally:
        logging.disable(previous)
    return {"folder": str(out), "criteria": C, "passed": all(c["ok"] for c in C.values()),
            "note": "SYNTHETIC session: it demonstrates the machinery end to end, not a trading result"}


def text(rep):
    L = ["COMPLETE SIMULATED SESSION (synthetic data) in %s" % rep["folder"]]
    for k, c in rep["criteria"].items():
        L.append("%s  %s" % ("PASS" if c["ok"] else "FAIL", k))
        for kk, v in c.items():
            if kk != "ok":
                L.append("        %s: %s" % (kk, json.dumps(v, default=str)[:400]))
    L.append("ALL %d CRITERIA PASS" % len(rep["criteria"]) if rep["passed"] else "NOT ALL CRITERIA PASS")
    return "\n".join(L)
