"""Phase 2 demonstrations: exits, reservations, restart with a resting stop, and a forward-session replay.

Each scenario runs the real engine (Engine, ExitManager, OMS, both risk layers, PaperBroker, ledger, ForwardRuntime) in its
own home folder; only the market events (or, for the forward replay, a small synthetic NSE data folder) are controlled.
The test strategy trades TEST* instruments only and is never a research result.
"""

import datetime as _dt
import json
import shutil
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from .. import calendar as cal
from . import models as MD
from .demo import CAPITAL, at, ev
from .engine import Engine, SimClock, load_config


def _cfg(**exits):
    cfg = load_config()
    s = cfg["strategies"][0]
    s["exits"] = dict(s["exits"], **exits)
    if "stop_pct" in exits:
        s["params"]["stop_pct"] = exits["stop_pct"]
    return cfg


def _home(root, name):
    h = Path(root) / name
    if h.exists():
        shutil.rmtree(h)
    h.mkdir(parents=True)
    return h


def _engine(home, cfg):
    e = Engine(home, cfg, SimClock())
    if e.broker.state.capital is None:
        e.init_capital(CAPITAL, at(9, 0))
    e.start("demo")
    return e


def _orders(e, iid=None):
    return [{"id": o.order_id, "role": o.role, "condition": o.condition, "type": o.order_type, "side": o.side, "qty": o.qty,
             "filled": o.filled, "avg": o.avg_price, "trigger": o.trigger, "state": o.state, "history": [h["state"] for h in o.history]}
            for o in e.state.orders.values() if iid is None or o.instrument_id == iid]


def _managed(e):
    return {pid: {k: m.get(k) for k in ("instrument_id", "qty", "stop", "initial_stop", "target", "high_water", "status",
                                        "close_reason", "gaps", "partials", "source")} for pid, m in e.state.managed.items()}


def _end(e, **extra):
    s = e.snapshot()
    out = {"orders": _orders(e), "managed": _managed(e), "positions": s["positions"], "realized": s["realized"], "costs": s["costs"],
           "cash": s["cash"], "reconcile": e.reconcile()}
    out.update(extra)
    e.broker.ledger.close()
    return out


def _buy(e, sym="TESTCO"):
    """Entry at 101.5, filled at the next print (50 units)."""
    e.process(ev(1, 10, 0, 0, 101.5, 10000, sym))
    e.process(ev(2, 10, 0, 5, 101.6, 12000, sym))


def strategy_exit(root):
    e = _engine(_home(root, "x_strategy_exit"), _cfg(stop_pct=5.0))
    _buy(e)
    e.process(ev(3, 10, 1, 0, 98.8, 14000))          # at or below 99: the test strategy's sell rule
    e.process(ev(4, 10, 1, 5, 98.7, 16000))
    return _end(e)


def stop_loss(root):
    e = _engine(_home(root, "x_stop_loss"), _cfg(stop_pct=1.0))
    _buy(e)
    e.process(ev(3, 10, 1, 0, 100.4, 14000))         # through the 1 % stop (100.48), above the sell rule's 99
    return _end(e)


def trailing(root):
    e = _engine(_home(root, "x_trailing"), _cfg(stop_pct=2.0, trail_pct=1.0))
    _buy(e)
    trail = []
    for n, (p, v) in enumerate(((103.0, 14000), (104.0, 16000), (103.5, 18000)), 3):
        e.process(ev(n, 10, 1, n, p, v))
        trail.append([m["stop"] for m in e.state.active_managed()])
    stop_trigger = [o.trigger for o in e.state.orders.values() if o.condition == "stop" and o.state not in MD.TERMINAL]
    e.process(ev(9, 10, 2, 0, 102.9, 20000))         # through the trailed stop (102.96)
    return _end(e, trail=trail, resting_trigger_before_exit=stop_trigger)


def partial_then_full(root):
    e = _engine(_home(root, "x_partial"), _cfg(stop_pct=2.0, target_pct=3.0, partials=[{"gain_pct": 1.0, "fraction": 0.5}]))
    _buy(e)
    e.process(ev(3, 10, 1, 0, 102.8, 14000))         # +1 %: sell half
    e.process(ev(4, 10, 1, 5, 102.9, 16000))
    mid = {"held": e.broker.state.positions["TESTCO"]["qty"],
           "stop_qty": [o.qty - o.filled for o in e.state.orders.values() if o.condition == "stop" and o.state not in MD.TERMINAL]}
    e.process(ev(5, 10, 2, 0, 104.8, 18000))         # +3 %: the target, the rest
    e.process(ev(6, 10, 2, 5, 104.9, 20000))
    return _end(e, after_partial=mid)


def gap_through_stop(root):
    e = _engine(_home(root, "x_gap"), _cfg(stop_pct=2.0))
    _buy(e)
    e.process(ev(3, 10, 1, 0, 95.0, 30000))          # far below the 99.65 stop in one print
    return _end(e)


def rejected_exit_retry(root):
    e = _engine(_home(root, "x_retry"), _cfg(stop_pct=5.0))
    _buy(e)
    e.process(ev(3, 10, 1, 0, 98.8, 14000))          # strategy exit sent
    ex = [o for o in e.state.orders.values() if o.condition == "strategy"][0]
    e.broker.exchange_reject(ex.order_id, "venue: exit refused (test)", at(10, 1, 1))
    e.process(ev(4, 10, 1, 5, 98.7, 14010))          # sees the rejection; the retry waits out its 60 s backoff
    waiting = len([o for o in e.state.orders.values() if o.condition == "strategy"])
    e.process(ev(5, 10, 2, 5, 98.7, 15000))          # after the backoff: the retry goes out
    e.process(ev(6, 10, 2, 10, 98.6, 16000))         # and fills
    return _end(e, attempts=[(o.order_id, o.state) for o in e.state.orders.values() if o.condition == "strategy"],
                orders_during_backoff=waiting)


def reservations(root):
    cfg = _cfg(stop_pct=2.0)
    cfg["strategies"][0]["max_exposure_pct"] = 8.0
    e = _engine(_home(root, "x_reservations"), cfg)
    e.process(ev(1, 10, 0, 0, 101.5, 10000))         # TESTCO entry: 5.1 % of capital, working (not filled yet)
    e.process(ev(1, 10, 0, 1, 101.5, 10000, "TESTTHIN"))   # TESTTHIN entry: would make 10.2 % with the reservation
    second = [o for o in e.state.orders.values() if o.instrument_id == "TESTTHIN"][0]
    first = [o for o in e.state.orders.values() if o.instrument_id == "TESTCO"][0]
    dup = e.broker.submit(e.oms.request(first, __import__("india_quant.engine.oms", fromlist=["x"]).instrument_for("TESTCO", "TEST")),
                          at(10, 0, 2))
    e.process(ev(2, 10, 0, 5, 101.6, 10300))         # 30 of 50 fill: 30 held + 20 reserved
    from .exposure import totals
    t, rows = totals(e)
    mid = {"rows": [(r["kind"], r["instrument_id"], r["qty"], round(r["value"], 2)) for r in rows if r["kind"] != "exit_pending"],
           "strategy_value": round(t["by_strategy"]["engine_test_threshold"]["value"], 2)}
    e.process(ev(3, 10, 0, 10, 101.7, 11000))        # the rest fills: the reservation becomes position
    t2, rows2 = totals(e)
    after = [(r["kind"], r["instrument_id"], r["qty"]) for r in rows2 if r["kind"] != "exit_pending"]
    return _end(e, second=(second.state, second.reasons), duplicate_submit=dup.status, during_partial=mid, after_fill=after)


def restart_with_stop(root):
    home = _home(root, "x_restart")
    cfg = _cfg(stop_pct=2.0)
    e = _engine(home, cfg)
    _buy(e)
    before = _orders(e)
    e.broker.ledger.close()                          # the process dies here
    e2 = Engine(home, cfg, SimClock())
    rec = e2.start("demo")
    e2.process(ev(3, 10, 1, 0, 101.0, 13000))        # no second stop is placed
    stops = [o for o in e2.state.orders.values() if o.condition == "stop"]
    e2.process(ev(4, 10, 1, 5, 99.4, 15000))         # the resting stop from before the restart fills
    return _end(e2, before_restart=before, recovery=rec, stop_orders=len(stops))


def duplicate_exit(root):
    e = _engine(_home(root, "x_dup_exit"), _cfg(stop_pct=5.0))
    _buy(e)
    e.process(ev(3, 10, 1, 0, 98.8, 10000))          # strategy exit sent; too little traded to fill
    m = e.state.active_managed()[0]
    again = e.exits._exit(m, "strategy", 50, ev(3, 10, 1, 0, 98.8, 10000), at(10, 1, 0), "again", True)
    e.process(ev(4, 10, 1, 5, 98.7, 10001))          # another sell signal while the exit works
    e.process(ev(4, 10, 1, 5, 98.7, 10001))          # the same event replayed
    exits = [o for o in e.state.orders.values() if o.condition == "strategy"]
    return _end(e, direct_second_call=again, strategy_exit_orders=len(exits))


def kill_allows_exits(root):
    e = _engine(_home(root, "x_kill"), _cfg(stop_pct=5.0))
    _buy(e)
    e.kill("demo: stop new risk", at(10, 0, 30))
    e.process(ev(1, 10, 0, 40, 101.5, 10000, "TESTTHIN"))  # an entry signal: refused
    blocked = [(o.state, o.reasons) for o in e.state.orders.values() if o.instrument_id == "TESTTHIN"]
    e.process(ev(3, 10, 1, 0, 98.8, 14000))          # the exit still goes out
    e.process(ev(4, 10, 1, 5, 98.7, 16000))
    return _end(e, entry_while_killed=blocked, kill=e.broker.state.kill_reason)


# ---------------------------------------------------------------- forward-session replay on a synthetic NSE data folder

def make_data_root(path, bars, watermark):
    """A minimal qdata folder: processed/cash_eq_adjusted.parquet and processed/manifest.json (as the daily run writes them)."""
    p = Path(path) / "processed"
    p.mkdir(parents=True, exist_ok=True)
    rows = [{"date": d, "symbol": s, "open": o, "high": h, "low": l, "close": c, "close_raw": c, "volume": v, "adj_factor": 1.0,
             "suspect_jump": False} for d, s, o, h, l, c, v in bars]
    pq.write_table(pa.Table.from_pylist(rows), p / "cash_eq_adjusted.parquet")
    (p / "manifest.json").write_text(json.dumps({"complete_through": str(watermark), "datasets": {"cash": str(watermark)}}), encoding="utf-8")


def forward_replay(root):
    from .service import Service
    data = Path(root) / "x_forward_data"
    if data.exists():
        shutil.rmtree(data)
    D = _dt.date
    bars = [(D(2026, 11, 2), "TESTCO", 100.0, 101.0, 99.5, 100.5, 40000),      # nothing: below 101
            (D(2026, 11, 3), "TESTCO", 100.8, 102.2, 100.6, 101.8, 50000),     # close 101.8: entry signal, sent at the close
            (D(2026, 11, 4), "TESTCO", 101.9, 103.0, 101.5, 102.4, 60000),     # filled at this close; stop placed
            (D(2026, 11, 5), "TESTCO", 99.3, 99.6, 97.0, 97.5, 80000),         # opens below the stop (triggered, no volume), fills at the close
            (D(2026, 11, 6), "TESTCO", 97.8, 98.5, 97.2, 98.0, 30000)]
    make_data_root(data, bars[:4], D(2026, 11, 5))
    home = _home(root, "x_forward")
    cfg = _cfg(stop_pct=2.0)
    e = Engine(home, cfg, SimClock())
    e.init_capital(CAPITAL, _dt.datetime(2026, 11, 2, 8, tzinfo=cal.ist()))
    e.broker.ledger.close()
    svc = Service(home, cfg, mode="forward", clock=SimClock())
    reason, reports = svc.run_forward(str(data), once=True)
    first = [(r["session"], len(r["signals"]), [(o["role"], o["condition"], o["state"]) for o in r["orders"]], len(r["fills"]),
              r["reconciliation"]["clean"]) for r in reports]
    svc.engine.broker.ledger.close()
    again = Service(home, cfg, mode="forward", clock=SimClock())             # nothing new: nothing is processed twice
    _, none = again.run_forward(str(data), once=True)
    again.engine.broker.ledger.close()
    make_data_root(data, bars, D(2026, 11, 6))                                # the daily run publishes 11-06
    third = Service(home, cfg, mode="forward", clock=SimClock())
    _, newer = third.run_forward(str(data), once=True)
    e3 = third.engine
    latest = json.loads((home / "reports" / "latest_session.json").read_text(encoding="utf-8"))
    return _end(e3, sessions=first, rerun=len(none), next_run=[r["session"] for r in newer], latest_report_session=latest["session"],
                latest_health=latest["monitor"]["health"], reports=sorted(p.name for p in (home / "reports" / "sessions").glob("*.json")),
                reason=reason)


SCENARIOS = [("strategy_exit", strategy_exit), ("stop_loss", stop_loss), ("trailing_stop", trailing),
             ("partial_then_full", partial_then_full), ("gap_through_stop", gap_through_stop),
             ("rejected_exit_retry", rejected_exit_retry), ("reservations", reservations), ("restart_with_stop", restart_with_stop),
             ("duplicate_exit", duplicate_exit), ("kill_allows_exits", kill_allows_exits), ("forward_replay", forward_replay)]


def run(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    report = {name: fn(root) for name, fn in SCENARIOS}
    (root / "demo_exits_report.json").write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")
    return report
