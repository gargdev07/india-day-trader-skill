"""Phase 3 acceptance demonstration: python -m india_quant.engine demo3 [--out DIR] [--data-root ../qdata]

Real components throughout (Service.run_forward, ForwardRuntime, ShadowEvaluator, warm-up, activation gate, Engine,
BarExecutor, ExitManager, OMS, both risk layers, PaperBroker, ledgers). The controlled part is the data: a small NSE-shaped
folder with development, HOLDOUT and forward bars. The holdout rows are poisoned (price 99,999): if any of them reached an
indicator, a signal, a fill or a report, the numbers would show it, and the guard would have raised first.

  BRKCO   a stock that makes a new 20-session high on 2026-11-04: the research strategy breakout_20d signals in SHADOW
  TESTCO  the engine's TEST strategy's instrument: the controlled, eligible path for actual paper orders

The research strategy is REJECTED in the registry. It is even listed in paper_enabled here, to show that the activation
gate still refuses it: approval cannot be bypassed by configuration. No research-strategy trade is made.
"""

import datetime as _dt
import json
import shutil
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from .. import calendar as cal
from . import models as MD
from .demo import CAPITAL
from .engine import Engine, SimClock, load_config
from .service import Service

D = _dt.date
FORWARD = [D(2026, 11, 2), D(2026, 11, 3), D(2026, 11, 4), D(2026, 11, 5), D(2026, 11, 6), D(2026, 11, 9), D(2026, 11, 11)]


def _weekdays(first, last):
    out, d = [], first
    while d <= last:
        if d.weekday() < 5:
            out.append(d)
        d += _dt.timedelta(days=1)
    return out


def synthetic_rows():
    rows = []
    dev = _weekdays(D(2025, 3, 3), D(2025, 10, 31))            # ~175 development sessions
    hold = _weekdays(D(2025, 11, 3), D(2026, 10, 30))[::20]      # some holdout sessions: POISON
    for k, d in enumerate(dev):
        rows.append((d, "BRKCO", 200 + 0.05 * k, 201 + 0.05 * k, 199 + 0.05 * k, 200 + 0.05 * k, 900000))
        rows.append((d, "TESTCO", 100.0, 100.5, 99.5, 100.0, 900000))
    for d in hold:
        rows.append((d, "BRKCO", 99999.0, 99999.0, 99999.0, 99999.0, 1))
        rows.append((d, "TESTCO", 99999.0, 99999.0, 99999.0, 99999.0, 1))
    brk = {FORWARD[0]: (208, 209, 207, 208.5), FORWARD[1]: (208.5, 209.5, 208, 209), FORWARD[2]: (209, 216, 208.8, 215),
           FORWARD[3]: (215, 217, 214, 216), FORWARD[4]: (216, 218, 215, 217), FORWARD[5]: (217, 219, 216, 218), FORWARD[6]: (218, 219, 217, 218)}
    tst = {FORWARD[0]: (100.0, 100.8, 99.6, 100.5), FORWARD[1]: (100.6, 102.2, 100.4, 101.8),   # 11-03 close 101.8: TEST entry signal
           FORWARD[2]: (101.9, 103.0, 101.5, 102.6),                                          # entry fills at this open; stop placed
           FORWARD[3]: (102.4, 104.0, 102.0, 103.6),                                          # trailing stop raised after this bar
           FORWARD[4]: (103.5, 103.9, 101.0, 101.4),                                          # the low reaches the raised stop
           FORWARD[5]: (101.3, 101.6, 100.9, 101.2), FORWARD[6]: (101.2, 101.5, 100.8, 101.0)}
    for d in FORWARD:
        o, h, l, c = brk[d]
        rows.append((d, "BRKCO", o, h, l, c, 1200000))
        o, h, l, c = tst[d]
        rows.append((d, "TESTCO", o, h, l, c, 1000000))
    return rows


def make_data_root(path, rows, watermark, cash_through=None):
    p = Path(path) / "processed"
    p.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pylist([{"date": d, "symbol": s, "open": o, "high": h, "low": l, "close": c, "close_raw": c, "volume": v,
                                          "adj_factor": 1.0, "suspect_jump": False} for d, s, o, h, l, c, v in rows]),
                   p / "cash_eq_adjusted.parquet")
    (p / "manifest.json").write_text(json.dumps({"complete_through": str(watermark),
                                                 "datasets": {"cash": str(cash_through or watermark)}}), encoding="utf-8")


def _cfg():
    cfg = load_config()
    s = cfg["strategies"][0]
    s["exits"] = dict(s["exits"], stop_pct=2.0, trail_pct=1.5)
    s["params"]["stop_pct"] = 2.0
    s["params"]["sell_at_or_below"] = 95.0                     # the stop, not the sell rule, closes the position
    cfg["paper_enabled"] = ["breakout_20d"]                      # listed, but REJECTED in the registry: the gate still says no
    cfg["shadow"]["universe_size"] = 10
    return cfg


def _fresh(root, name):
    h = Path(root) / name
    if h.exists():
        shutil.rmtree(h)
    h.mkdir(parents=True)
    return h


def acceptance(root):
    root = Path(root)
    data = _fresh(root, "p3_data")
    rows = synthetic_rows()
    cfg = _cfg()
    home = _fresh(root, "p3_home")
    e0 = Engine(home, cfg, SimClock())
    e0.init_capital(CAPITAL, _dt.datetime(2026, 11, 2, 8, tzinfo=cal.ist()))
    e0.broker.ledger.close()
    out = {}
    # 15 (first part). incomplete publication: the watermark says 11-03 but cash data only reaches 11-02
    make_data_root(data, [r for r in rows if r[0] <= FORWARD[1]], FORWARD[1], cash_through=FORWARD[0])
    svc = Service(home, cfg, mode="forward", clock=SimClock())
    _, reps = svc.run_forward(str(data), once=True)
    out["incomplete_data"] = [(r["session"], "skipped" if r.get("skipped") else "processed",
                               (r.get("data") or {}).get("problems")) for r in reps]
    svc.engine.broker.ledger.close()
    # 1-11. complete data through 11-05: warm-up, shadow, gate, the test path's entry, stop, trailing, monitoring
    make_data_root(data, [r for r in rows if r[0] <= FORWARD[3]], FORWARD[3])
    svc = Service(home, cfg, mode="forward", clock=SimClock())
    _, reps = svc.run_forward(str(data), once=True)
    e = svc.engine
    out["sessions_first_run"] = [(r["session"], len(r.get("signals", [])), [(o["role"], o["condition"], o["state"]) for o in r.get("orders", [])],
                                  len(r.get("fills", [])), (r.get("shadow") or {}).get("signals")) for r in reps]
    out["activation"] = {k: (v["status"], v["paper_enabled"], v["active"], v["reasons"]) for k, v in reps[-1]["activation"].items()
                         if k in ("breakout_20d", "momentum_12_1")}
    out["active_strategies"] = reps[-1]["active_strategies"]
    out["warmup"] = _warmup_evidence(home)
    from ..paper.ledger import Ledger
    from .sessions import shadow_summary
    led = Ledger(home / "shadow" / "shadow_ledger.sqlite")
    sig = next((ev["payload"] for ev in led.events("shadow_signal") if ev["payload"]["strategy"] == "breakout_20d"
                and ev["payload"]["instrument"] == "BRKCO"), None)
    led.close()
    out["shadow_signal"] = sig
    out["shadow_summary"] = {k: v for k, v in (shadow_summary(home) or {}).items() if k != "by_strategy"}
    out["position_after_first_run"] = {k: (p["qty"], p["avg"]) for k, p in e.broker.state.open_positions().items()}
    m = e.state.active_managed()
    out["managed_after_first_run"] = [(x["instrument_id"], x["initial_stop"], x["stop"], x["high_water"]) for x in m]
    out["stop_orders"] = [(o.trigger, o.qty, o.state) for o in e.state.orders.values() if o.condition == "stop"]
    out["gate_on_research_order"] = _gate_probe(e)
    from .sessions import monitor
    mon = monitor(e, data_root=str(data))
    out["monitor"] = {"health": mon["health"], "active": mon["strategy_monitoring"]["active"],
                      "approved": mon["strategy_monitoring"]["approved"], "shadow_signals": (mon["shadow"] or {}).get("signals"),
                      "positions": list(mon["trading"]["positions"]), "stops": mon["trading"]["protective_stops"]}
    e.broker.ledger.close()                                   # 12. the process stops here (restart below)
    # 12-13. restart; the same sessions are not processed again; new sessions 11-06 .. 11-11
    svc2 = Service(home, cfg, mode="forward", clock=SimClock())
    _, again = svc2.run_forward(str(data), once=True)
    out["duplicate_session_run"] = len(again)
    svc2.engine.broker.ledger.close()
    make_data_root(data, rows, FORWARD[-1])
    svc3 = Service(home, cfg, mode="forward", clock=SimClock())
    _, later = svc3.run_forward(str(data), once=True)
    e3 = svc3.engine
    out["sessions_after_restart"] = [(r["session"], [(o["role"], o["condition"], o["state"]) for o in r.get("orders", [])], len(r.get("fills", [])))
                                     for r in later]
    out["recovery"] = e3.state.recoveries[-1]["actions"] if e3.state.recoveries else None
    out["orders_final"] = [(o.role, o.condition, o.order_type, o.qty, o.filled, o.avg_price, o.trigger, o.state) for o in e3.state.orders.values()]
    out["managed_final"] = [(x["instrument_id"], x["initial_stop"], x["stop"], x["status"], x.get("close_reason"), x.get("gaps"))
                            for x in e3.state.managed.values()]
    snap = e3.snapshot()
    out["pnl"] = {k: snap[k] for k in ("cash", "realized", "costs", "positions", "pnl_by_day")}
    out["reconcile"] = e3.reconcile()
    out["ledger_intact"] = e3.broker.ledger.verify() == []
    led = Ledger(home / "shadow" / "shadow_ledger.sqlite")
    out["shadow_ledger_intact"] = led.verify() == []
    out["shadow_sessions"] = sorted({ev["payload"]["date"] for ev in led.events("shadow_session_done")})
    led.close()
    out["research_orders_reaching_the_broker"] = sum(1 for o in e3.state.orders.values() if not o.test and o.order_id in e3.broker.state.orders)
    out["research_orders_refused_by_the_gate"] = sum(1 for o in e3.state.orders.values() if not o.test and o.state == "REJECTED")
    out["shadow_records_in_paper_ledger"] = sum(1 for x in e3.broker.ledger.events() if x["kind"].startswith("shadow_"))
    e3.broker.ledger.close()
    return out


def _gate_probe(e):
    """A hand-made order for the REJECTED research strategy, routed like any other: the activation gate refuses it."""
    sig = MD.Signal("breakout_20d", "BRKCO", "BUY", "probe-1", _dt.datetime(2026, 11, 5, 15, 29, tzinfo=cal.ist()), "gate probe",
                    stop_loss=200.0, qty=10, sector="TEST")
    o, _ = e.oms.create(sig.ts, sig, 10, ref_price=216.0)
    from .demo import ev
    class E:                                                   # the routing needs only a price
        price = 216.0
    e._route(o, E, sig.ts)
    del ev
    return {"state": o.state, "reasons": o.reasons, "reached_broker": o.order_id in e.broker.state.orders}


def _warmup_evidence(home):
    p = sorted((Path(home) / "shadow").glob("warmup_*.parquet"))
    if not p:
        return None
    t = pq.read_table(p[-1])
    ds = sorted(set(t["date"].to_pylist()))
    closes = t["c"].to_pylist()
    return {"file": p[-1].name, "first": str(ds[0]), "last": str(ds[-1]), "sessions": len(ds),
            "holdout_rows": sum(1 for d in ds if D(2025, 11, 1) <= d <= D(2026, 10, 30)), "max_close": max(closes)}


def bounded_retry(root):
    """An exit refused by the venue three times: backoff between attempts, then EXHAUSTED: the kill switch, the position kept
    and flagged; nothing more is tried until an operator resets it; then the exit fills."""
    from .demo import _open, at, ev
    home = _fresh(root, "p3_retry")
    cfg = load_config()
    cfg["strategies"][0]["exits"]["stop_pct"] = 5.0
    cfg["strategies"][0]["params"]["stop_pct"] = 5.0
    e = _open(home, cfg)
    e.start("demo")
    e.process(ev(1, 10, 0, 0, 101.5, 10000))
    e.process(ev(2, 10, 0, 5, 101.6, 12000))
    t = [(10, 1, 0), (10, 2, 5), (10, 4, 10), (10, 8, 15), (10, 9, 0), (10, 30, 0), (10, 35, 0)]
    log = []
    vol = 14000
    for n, (h, m_, s) in enumerate(t, 3):
        e.process(ev(n, h, m_, s, 98.8, vol))
        vol += 10
        for o in [o for o in e.state.orders.values() if o.condition == "strategy" and o.state == "SUBMITTED"]:
            e.broker.exchange_reject(o.order_id, "venue: exit refused (test %d)" % n, at(h, m_, s + 1))
        mm = e.state.active_managed()[0]
        log.append({"at": "%02d:%02d:%02d" % (h, m_, s), "attempts": len([o for o in e.state.orders.values() if o.condition == "strategy"]),
                    "retry": (mm.get("retries") or {}).get("strategy", {}).get("status"), "kill": bool(e.broker.state.kill_reason)})
    mm = e.state.active_managed()[0]
    exhausted = {"retry": mm["retries"]["strategy"], "unresolved": mm.get("unresolved_exit"), "kill": e.broker.state.kill_reason,
                 "position": e.broker.state.positions["TESTCO"]["qty"], "alerts": [a["reason"] for a in mm["alerts"]]}
    e.broker.ledger.close()
    e2 = Engine(home, cfg, SimClock())                        # a restart keeps the exhausted state
    e2.start("demo")
    after_restart = (e2.state.active_managed()[0]["retries"]["strategy"]["status"], len([o for o in e2.state.orders.values()
                                                                                          if o.condition == "strategy"]))
    e2.process(ev(20, 10, 40, 0, 98.7, 16000))
    no_attempt = len([o for o in e2.state.orders.values() if o.condition == "strategy"])
    problems = e2.exits.reset_retry(e2.state.active_managed()[0]["position_id"], "operator: venue fixed", at(10, 45, 0))
    e2.process(ev(21, 10, 46, 0, 98.7, 17000))
    e2.process(ev(22, 10, 46, 5, 98.6, 19000))
    final = [(o.state, o.filled) for o in e2.state.orders.values() if o.condition == "strategy"]
    r = {"timeline": log, "exhausted": exhausted, "after_restart": after_restart, "attempts_while_exhausted": no_attempt,
         "reset_problems": problems, "final_attempts": final, "position": e2.broker.state.positions["TESTCO"]["qty"],
         "kill_still_on": e2.broker.state.kill_reason, "reconcile": e2.reconcile()}
    e2.broker.ledger.close()
    return r


def real_forward(root, data_root):
    """The forward runtime and shadow evaluation on the real NSE data, in a fresh home: what an autonomous run does today."""
    home = _fresh(root, "p3_real")
    cfg = load_config()
    e = Engine(home, cfg, SimClock())
    e.init_capital(CAPITAL, _dt.datetime(2026, 11, 2, 8, tzinfo=cal.ist()))
    e.broker.ledger.close()
    svc = Service(home, cfg, mode="forward", clock=SimClock())
    _, reps = svc.run_forward(str(data_root), once=True)
    from .sessions import shadow_summary
    sh = shadow_summary(home)
    e = svc.engine
    out = {"sessions": [(r["session"], r.get("skipped", False), len(r.get("orders", [])), len(r.get("fills", [])),
                         (r.get("shadow") or {}).get("signals"), r["reconciliation"]["clean"] if "reconciliation" in r else None) for r in reps],
           "active_strategies": reps[-1]["active_strategies"] if reps else None,
           "actual_orders": len(e.state.orders), "actual_fills": sum(1 for _ in e.broker.ledger.events("fill")),
           "shadow": {k: v for k, v in (sh or {}).items() if k != "by_strategy"},
           "shadow_by_strategy": (sh or {}).get("by_strategy", {}),
           "reconcile": e.reconcile()}
    e.broker.ledger.close()
    return out


def run(root, data_root=None):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    rep = {"acceptance": acceptance(root), "bounded_retry": bounded_retry(root)}
    if data_root:
        rep["real_forward"] = real_forward(root, data_root)
    (root / "demo_phase3_report.json").write_text(json.dumps(rep, indent=1, default=str), encoding="utf-8")
    return rep
