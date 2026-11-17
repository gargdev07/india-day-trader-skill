"""python -m india_quant.engine COMMAND [--home DIR]       (paper only; docs/PAPER_ENGINE.md)

  init --capital N          open the paper account of this engine home
  start [--clock sim]       start the engine as a background process (survives this terminal and any AI session)
  run [--replay ...]        run in the foreground: the event inbox (default) or an NSE end-of-day replay
  run/start --forward --data-root ../qdata
                            the forward paper runtime: every new eligible NSE session, then wait for the next
  session --data-root ../qdata [--through DATE]
                            process the pending forward sessions once, write their reports, and stop
  monitor [--data-root D]   machine-readable: health, sessions, strategies (registered / approved / active / shadow),
                            positions, stops, targets, exit retries, P&L, risk use, data freshness, reconciliation
  dashboard [--data-root D] the same, readable
  retry-exit --position P --reason R
                            operator action: a fresh retry budget for an exhausted exit
  shadow [--data-root D]    the shadow evaluation summary (hypothetical; separate from actual paper trading)
  report [--date D]         the machine-readable session report (latest by default)
  stop                      ask the running engine to stop after its current event, and wait for it
  status                    process, health, kill switch, cash, equity, counts
  positions | orders | signals | pnl
  enable/disable STRATEGY --reason R
  kill --reason R           the global kill switch (no new risk; working entries cancelled)
  resume --reason R         release it, only when the loss limits permit
  event --instrument I --price P [--volume V] [--ts ISO] [--kind QUOTE]
                            drop a controlled event into the running engine's inbox
  verify                    ledger hash chain and the positions / cash / fills reconciliation
  demo [--out DIR]          the deterministic end-to-end demonstration (its own folders; never this home's ledger)
  demo3 [--out DIR] [--data-root ../qdata]
                            the phase 3 acceptance demonstration, and with --data-root a real forward replay (shadow + actual)

--home defaults to $INDIA_QUANT_ENGINE_HOME, else <repository>/../paper_engine: execution data never lives in qdata or
research/. Exit codes: 0 done, 1 refused or failed, 3 another engine holds this home.
"""

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def default_home():
    return Path(os.environ.get("INDIA_QUANT_ENGINE_HOME") or REPO.parent / "paper_engine")


def _print(x):
    print(json.dumps(x, indent=1, default=str))


def _engine(home):
    from .engine import Engine, WallClock
    return Engine(home, clock=WallClock())


def _now():
    from .. import calendar as cal
    return dt.datetime.now(cal.ist())


def _mutate(home, cmd, **args):
    """Through the running engine's inbox, or directly under the engine lock when none runs."""
    from ..live import runtime as RT
    from . import service as SV
    if SV.lock_holder(home):
        path = SV.send_control(home, cmd, **args)
        print("sent to the running engine: %s" % path.name)
        done = path.parent / "done" / path.name
        for _ in range(100):
            if done.exists():
                print(json.loads(done.read_text(encoding="utf-8"))["result"])
                return 0
            time.sleep(0.1)
        print("queued; the engine applies it between events")
        return 0
    lock = RT.RunLock(Path(home) / "engine.lock")
    try:
        lock.acquire()
    except RT.LockHeld as e:
        print("LOCKED: %s" % e)
        return 3
    try:
        e = _engine(home)
        result, _ = SV.apply_control(e, dict(args, cmd=cmd), _now())
        print(result)
        e.broker.ledger.close()
        return 0 if not result.startswith(("not ", "unknown", "failed")) else 1
    finally:
        lock.release()


def _require_qdata(ap, root):
    """A forward engine on a folder without NSE data would run "healthy" and never evaluate a session (17 Nov 2026: a
    mangled path, ..qdata, ran 1.5 h unnoticed). Refused before it starts."""
    m = Path(root).resolve() / "processed" / "manifest.json"
    if not m.exists():
        ap.error("--data-root %s has no processed/manifest.json: not a qdata folder (refused)" % Path(root).resolve())


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m india_quant.engine")
    ap.add_argument("cmd", choices=["init", "start", "run", "stop", "status", "positions", "orders", "signals", "pnl", "enable",
                                    "disable", "kill", "resume", "event", "verify", "demo", "session", "monitor", "report",
                                    "dashboard", "retry-exit", "shadow", "demo3"])
    ap.add_argument("--position")
    ap.add_argument("--condition")
    ap.add_argument("--forward", action="store_true", help="run/start: the forward paper runtime on --data-root")
    ap.add_argument("--through", help="session/run --forward: process sessions up to this date only")
    ap.add_argument("--date", help="report: the session")
    ap.add_argument("--poll-seconds", type=float)
    ap.add_argument("strategy", nargs="?")
    ap.add_argument("--home", default=None)
    ap.add_argument("--capital", type=float)
    ap.add_argument("--reason")
    ap.add_argument("--replay", action="store_true", help="run: replay NSE end-of-day bars instead of the event inbox")
    ap.add_argument("--data-root", help="run --replay: the qdata folder")
    ap.add_argument("--symbols", help="run --replay: comma-separated NSE symbols")
    ap.add_argument("--from", dest="first")
    ap.add_argument("--to", dest="last")
    ap.add_argument("--max-seconds", type=float)
    ap.add_argument("--clock", choices=["wall", "sim"], default="wall",
                    help="run/start: wall = real time (stale events refused); sim = the events' own timestamps (controlled tests)")
    ap.add_argument("--instrument")
    ap.add_argument("--price", type=float)
    ap.add_argument("--volume", type=int)
    ap.add_argument("--ts")
    ap.add_argument("--kind", default="QUOTE")
    ap.add_argument("--out")
    ap.add_argument("--limit", type=int, default=20)
    a = ap.parse_args(argv)
    home = Path(a.home) if a.home else default_home()
    from . import service as SV

    if a.cmd == "demo":
        from . import demo
        out = Path(a.out) if a.out else home.parent / (home.name + "_demo")
        report = demo.run(out)
        lc = report["lifecycle"]
        print("demo folders: %s" % out)
        print("signal:   %s" % json.dumps(lc["signal"]))
        print("fill:     %s" % json.dumps(lc["fill"]))
        print("order:    %s" % json.dumps(lc["orders"]))
        print("restart:  recovered equal %s; replay of the same events -> %s; fills %d, orders %d" % (
            lc["recovered_equal"], lc["replay_results"], lc["fills_after_replay"], lc["orders_after_replay"]))
        print("exit:     %s" % json.dumps({k: lc["after_exit"][k] for k in ("cash", "realized", "costs", "positions", "pnl_by_day")}))
        print("reconcile %s; ledger intact %s" % (lc["reconcile_final"] or "clean", lc["ledger_intact"]))
        for name in ("risk_rejection", "broker_rejection", "venue_rejection", "thin_liquidity", "partial_fill",
                     "duplicates_and_bad_events", "stale_event", "kill_switch", "interrupted", "control_stop"):
            print("%-26s %s" % (name, json.dumps(report[name], default=str)[:400]))
        print("full report: %s" % (out / "demo_report.json"))
        from . import demo_exits
        rep = demo_exits.run(out)
        print("\nphase 2: exits, reservations, restart with a resting stop, forward sessions")
        for name, r in rep.items():
            ex = [(o["condition"], o["type"], o["qty"], o["filled"], o["avg"], o["trigger"], o["state"]) for o in r["orders"]
                  if o["role"] == "exit"]
            closed = [(m["status"], m["close_reason"]) for m in r["managed"].values()]
            print("%-22s exits %s | positions %s | realized %s | reconcile %s" % (
                name, ex, {k: v["qty"] for k, v in r["positions"].items()}, r["realized"], r["reconcile"] or "clean"))
            if closed:
                print("%-22s   policy %s" % ("", closed))
        print("full report: %s" % (out / "demo_exits_report.json"))
        return 0

    if a.cmd == "demo3":
        from . import demo_phase3
        out = Path(a.out) if a.out else home.parent / (home.name + "_demo3")
        rep = demo_phase3.run(out, a.data_root)
        acc, ret = rep["acceptance"], rep["bounded_retry"]
        print("phase 3 acceptance (controlled data with poisoned holdout rows; real components):")
        for k in ("incomplete_data", "warmup", "activation", "active_strategies", "gate_on_research_order", "sessions_first_run",
                  "managed_after_first_run", "duplicate_session_run", "sessions_after_restart", "managed_final", "pnl", "reconcile",
                  "ledger_intact", "shadow_ledger_intact", "shadow_sessions", "research_orders_reaching_the_broker",
                  "shadow_records_in_paper_ledger"):
            print("  %-36s %s" % (k, json.dumps(acc[k], default=str)[:300]))
        print("  %-36s %s" % ("shadow_signal (BRKCO)", json.dumps({x: acc["shadow_signal"][x] for x in (
            "strategy", "direction", "reference_price", "rationale", "risk", "lookback_crosses_holdout_gap", "qualifies_for_paper",
            "not_qualifying_because")}, default=str)[:600]))
        print("bounded exit retry:")
        for k in ("timeline", "exhausted", "after_restart", "attempts_while_exhausted", "final_attempts", "position", "reconcile"):
            print("  %-36s %s" % (k, json.dumps(ret[k], default=str)[:400]))
        if "real_forward" in rep:
            rf = rep["real_forward"]
            print("real NSE forward data (%s):" % a.data_root)
            print("  sessions (date, skipped, actual orders, actual fills, shadow signals, reconciled):")
            for x in rf["sessions"]:
                print("   ", x)
            print("  active strategies: %s; actual orders %d, actual fills %d; reconcile %s" % (
                rf["active_strategies"] or "none", rf["actual_orders"], rf["actual_fills"], rf["reconcile"] or "clean"))
            print("  SHADOW: %s" % json.dumps(rf["shadow"], default=str))
            for sid, v in sorted(rf["shadow_by_strategy"].items()):
                print("    %-22s signals %4d qualifying %d gap-flagged %4d trades %3d sum R %8s net Rs %10s" % (
                    sid, v["signals"], v["qualifying_for_paper"], v["gap_flagged"], v["closed_trades"], v["sum_r_net"], v["net_inr"]))
        print("full report: %s" % (out / "demo_phase3_report.json"))
        return 0

    if a.cmd == "start":
        holder = SV.lock_holder(home)
        if holder:
            print("already running: pid %s since %s" % (holder["pid"], holder.get("at")))
            return 3
        home.mkdir(parents=True, exist_ok=True)
        (home / "logs").mkdir(exist_ok=True)
        flags = 0
        if os.name == "nt":
            flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP | getattr(subprocess, "CREATE_NO_WINDOW", 0)
        args = [sys.executable, "-m", "india_quant.engine", "run", "--home", str(home), "--clock", a.clock]
        if a.forward:
            if not a.data_root:
                ap.error("start --forward needs --data-root")
            _require_qdata(ap, a.data_root)
            args += ["--forward", "--data-root", str(Path(a.data_root).resolve())]
            if a.poll_seconds:
                args += ["--poll-seconds", str(a.poll_seconds)]
        with open(home / "logs" / "engine.stdout.log", "a", encoding="utf-8") as fh:
            p = subprocess.Popen(args, cwd=str(REPO), stdin=subprocess.DEVNULL, stdout=fh, stderr=subprocess.STDOUT,
                                 creationflags=flags, close_fds=True, start_new_session=(os.name != "nt"))
        for _ in range(100):
            st = home / "engine_status.json"
            if st.exists():
                doc = json.loads(st.read_text(encoding="utf-8"))
                if doc.get("pid") == p.pid and doc.get("state", "").startswith(("running", "degraded")):
                    print("engine started: pid %d, home %s (%s)" % (p.pid, home, doc["state"]))
                    return 0
            if p.poll() is not None:
                print("the engine exited at start (code %s): see %s" % (p.returncode, home / "logs"))
                return 1
            time.sleep(0.1)
        print("engine pid %d started but has not reported yet: see %s" % (p.pid, home / "logs"))
        return 0

    if a.cmd == "run":
        SV.setup_logging(home)
        from ..live.runtime import LockHeld
        if a.forward:
            if not a.data_root:
                ap.error("run --forward needs --data-root")
            _require_qdata(ap, a.data_root)
            from .engine import SimClock
            svc = SV.Service(home, mode="forward", clock=SimClock())
            try:
                reason, reports = svc.run_forward(a.data_root, a.poll_seconds,
                                                  through=dt.date.fromisoformat(a.through) if a.through else None)
            except LockHeld as e:
                print("LOCKED: %s" % e)
                return 3
            print("forward runtime stopped: %s (%d sessions)" % (reason, len(reports)))
            return 0 if not reason.startswith(("failed", "halted")) else 1
        if a.replay:
            from .events import ReplaySource
            if not (a.data_root and a.symbols and a.first and a.last):
                ap.error("run --replay needs --data-root, --symbols, --from and --to")
            src = ReplaySource(a.data_root, [s.strip() for s in a.symbols.split(",")], dt.date.fromisoformat(a.first),
                               dt.date.fromisoformat(a.last))
            svc = SV.Service(home, mode="replay")
            try:
                out = svc.run_events(src)
            except LockHeld as e:
                print("LOCKED: %s" % e)
                return 3
            print("replayed %d events; %s" % (len(out), json.dumps(svc.engine.snapshot(), default=str)))
            return 0
        from .engine import SimClock, WallClock
        svc = SV.Service(home, mode="spool", clock=SimClock() if a.clock == "sim" else WallClock())
        try:
            reason = svc.run_spool(max_seconds=a.max_seconds)
        except LockHeld as e:
            print("LOCKED: %s" % e)
            return 3
        print("engine stopped: %s" % reason)
        return 0 if not reason.startswith(("failed", "halted")) else 1

    if a.cmd == "stop":
        holder = SV.lock_holder(home)
        if not holder:
            print("no engine is running on %s" % home)
            return 0
        SV.send_control(home, "stop", reason=a.reason or "stop command")
        for _ in range(300):
            if not SV.lock_holder(home):
                print("engine stopped (pid %s)" % holder["pid"])
                return 0
            time.sleep(0.1)
        print("the engine (pid %s) has not stopped yet; it stops after its current event" % holder["pid"])
        return 1

    if a.cmd == "session":
        if not a.data_root:
            ap.error("session needs --data-root")
        SV.setup_logging(home, also_console=False)
        from ..live.runtime import LockHeld
        from .engine import SimClock
        svc = SV.Service(home, mode="forward", clock=SimClock())
        try:
            reason, reports = svc.run_forward(a.data_root, once=True,
                                              through=dt.date.fromisoformat(a.through) if a.through else None)
        except LockHeld as e:
            print("LOCKED: %s" % e)
            return 3
        for r in reports:
            print("%s: %s" % (r["session"], "skipped (data not fresh): %s" % r["data"]["problems"] if r.get("skipped") else
                              "%d events, %d signals, %d orders, %d fills, reconciliation %s" % (
                                  r["events"]["accepted"], len(r["signals"]), len(r["orders"]), len(r["fills"]),
                                  "clean" if r["reconciliation"]["clean"] else r["reconciliation"]["problems"])))
        if not reports:
            print("no pending forward session")
        print("stopped: %s; reports in %s" % (reason, home / "reports"))
        return 0 if not reason.startswith(("failed", "halted")) else 1

    if a.cmd == "report":
        p = home / "reports" / ("sessions/%s.json" % a.date if a.date else "latest_session.json")
        if not p.exists():
            print("no report %s" % p)
            return 1
        print(p.read_text(encoding="utf-8"))
        return 0

    if a.cmd == "init":
        if not a.capital:
            ap.error("init needs --capital")
        if SV.lock_holder(home):
            print("stop the engine before opening an account")
            return 1
        e = _engine(home)
        e.init_capital(a.capital, _now())
        print("paper account opened with Rs %.2f in %s" % (a.capital, home))
        return 0

    if a.cmd == "retry-exit":
        if not (a.position and a.reason):
            ap.error("retry-exit needs --position and --reason")
        return _mutate(home, "retry-exit", reason=a.reason, position=a.position, condition=a.condition)

    if a.cmd == "shadow":
        from .sessions import shadow_summary
        _print(shadow_summary(home) or {"shadow": "no shadow ledger in %s" % home})
        return 0

    if a.cmd in ("kill", "resume", "enable", "disable"):
        if not a.reason:
            ap.error("%s needs --reason" % a.cmd)
        if a.cmd in ("enable", "disable") and not a.strategy:
            ap.error("%s needs a STRATEGY" % a.cmd)
        return _mutate(home, a.cmd, reason=a.reason, strategy=a.strategy)

    if a.cmd == "event":
        from .models import MarketEvent
        if not (a.instrument and a.price):
            ap.error("event needs --instrument and --price")
        ts = dt.datetime.fromisoformat(a.ts) if a.ts else _now()
        ev = MarketEvent("cli-%s-%s" % (a.instrument, ts.strftime("%Y%m%dT%H%M%S%f")), "controlled", a.instrument, a.kind, ts,
                         a.price, a.volume, sector="TEST" if a.instrument.startswith("TEST") else None)
        d = Path(home) / "inbox" / "events"
        d.mkdir(parents=True, exist_ok=True)
        from ..data.atomic import publish_text
        publish_text(d / ("%s.json" % ev.event_id), json.dumps(ev.to_dict()))
        print("event queued: %s" % ev.event_id)
        return 0

    # read-only views
    if not (home / "ledger.sqlite").exists():
        print("no engine ledger in %s: python -m india_quant.engine init --capital N" % home)
        return 1
    e = _engine(home)
    snap = e.snapshot(_now())
    if a.cmd in ("monitor", "dashboard"):
        from .sessions import monitor
        doc = monitor(e, data_root=a.data_root)
        if a.cmd == "dashboard":
            holder = SV.lock_holder(home)
            print(dashboard_text(doc, holder))
            e.broker.ledger.close()
            return 0 if doc["health"] == "ok" else 1
        holder = SV.lock_holder(home)
        doc["process"] = {"running": True, "pid": holder["pid"]} if holder else {"running": False}
        _print(doc)
        e.broker.ledger.close()
        return 0 if doc["health"] == "ok" else 1
    if a.cmd == "status":
        st = home / "engine_status.json"
        holder = SV.lock_holder(home)
        _print({"process": ({"running": True, "pid": holder["pid"], "since": holder.get("at")} if holder else {"running": False}),
                "heartbeat": json.loads(st.read_text(encoding="utf-8")) if st.exists() else None,
                "account": {k: snap[k] for k in ("capital", "cash", "equity", "realized", "unrealized", "costs", "kill_switch",
                                                 "disabled", "halted")},
                "counts": {k: snap[k] for k in ("events_total", "rejected_events", "signals_total", "orders_total", "errors",
                                                "ledger_events")},
                "strategies": snap["strategies"], "open_orders": len(snap["open_orders"]), "positions": len(snap["positions"])})
    elif a.cmd == "positions":
        _print(snap["positions"])
    elif a.cmd == "orders":
        rows = sorted(e.state.orders.values(), key=lambda o: o.created_at)[-a.limit:]
        _print([{"order_id": o.order_id, "strategy": o.strategy, "test": o.test, "instrument": o.instrument_id, "side": o.side,
                 "qty": o.qty, "filled": o.filled, "avg": o.avg_price, "state": o.state, "history": o.history} for o in rows])
    elif a.cmd == "signals":
        rows = sorted(e.state.signals.values(), key=lambda s: s["recorded_at"])[-a.limit:]
        _print(rows + [{"suppressed": x} for x in e.state.suppressed[-a.limit:]])
    elif a.cmd == "pnl":
        _print({k: snap[k] for k in ("pnl_by_day", "realized", "unrealized", "costs", "closed_by_strategy", "cash", "equity")})
    elif a.cmd == "verify":
        problems = e.broker.ledger.verify() + e.reconcile()
        _print({"ledger_events": e.broker.ledger.seq, "problems": problems})
        return 1 if problems else 0
    e.broker.ledger.close()
    return 0


def dashboard_text(d, holder):
    L = []
    L.append("INDIA QUANT paper engine: %s%s" % (d["health"].upper(), ("  (" + "; ".join(d["health_reasons"][:4]) + ")") if d["health_reasons"] else ""))
    L.append("process: %s" % ("running, pid %s" % holder["pid"] if holder else "not running"))
    eng = d.get("engine") or {}
    L.append("last session: %s   last recovery: %s" % (eng.get("last_successful_session"), (eng.get("last_recovery") or {}).get("at")))
    da = d.get("data")
    if da:
        L.append("data: NSE watermark %s, cash %s, Nifty 50 %s, Nifty Bank %s; behind: %s; session failures %s" % (
            da["last_nse_session"], da["cash"], da["index_nifty50"], da["index_niftybank"], da["sessions_behind"], da["session_failures"] or "none"))
        v = da.get("last_session_validation") or {}
        if v:
            L.append("      last session bars: %s requested, missing %s, invalid %s" % (v.get("instruments_requested"), v.get("missing") or "none",
                                                                                   v.get("invalid") or "none"))
    sm = d["strategy_monitoring"]
    L.append("strategies: %d registered (%d cash daily), approved %s, paper-enabled %s, ACTIVE %s, test %s" % (
        sm["registered"], sm["registered_cash_daily"], sm["approved"] or "none", sm["paper_enabled"] or "none", sm["active"] or "none",
        sm["test_strategies"]))
    t = d["trading"]
    L.append("ACTUAL paper: %d positions, %d pending orders, kill switch %s" % (len(t["positions"]), len(t["pending_orders"]), d["kill_switch"]))
    for iid, p in t["positions"].items():
        L.append("   %-12s %6d @ %-9s mark %-9s unrealized %s (%s)" % (iid, p["qty"], p["avg"], p["mark"], p["unrealized"], p["strategy"]))
    for pid, st in t["protective_stops"].items():
        L.append("   %s: stop %s, target %s" % (pid, [(x["trigger"], x["qty"], x["state"]) for x in st], t["targets"].get(pid)))
    if t["exit_retries"]:
        L.append("   exit retries: %s" % t["exit_retries"])
    pnl = d["pnl"]
    L.append("P&L: realized %s, unrealized %s, costs %s, cash %s, equity %s" % (pnl["realized"], pnl["unrealized"], pnl["costs"], pnl["cash"],
                                                                         pnl["equity"]))
    ru = d.get("risk_utilization") or {}
    if ru:
        L.append("risk use: exposure %s%% of %s%%, risk %s%% of %s%%, reserved Rs %s" % (
            ru["total_exposure_pct"], ru["total_exposure_limit_pct"], ru["total_risk_pct"], ru["total_risk_limit_pct"], ru["reserved_entries_value"]))
    L.append("reconciliation: %s" % ("clean" if d["reconciliation"]["clean"] else d["reconciliation"]["problems"]))
    sh = d.get("shadow")
    if sh:
        L.append("SHADOW (hypothetical, separate ledger): %d sessions, %d signals, %d open, %d closed" % (
            sh["sessions_evaluated"], sh["signals"], sh["open_positions"], sh["closed_trades"]))
        for sid, s in sorted(sh["by_strategy"].items()):
            L.append("   %-22s signals %4d (qualifying %d, gap-flagged %d)  trades %3d  sum R %8s  net Rs %10s" % (
                sid, s["signals"], s["qualifying_for_paper"], s["gap_flagged"], s["closed_trades"], s["sum_r_net"], s["net_inr"]))
    return "\n".join(L)


if __name__ == "__main__":
    sys.exit(main())
