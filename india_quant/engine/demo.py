"""The deterministic end-to-end demonstration: python -m india_quant.engine demo --home <folder>

Every scenario runs the real engine (Service, Engine, OMS, risk gate, PaperBroker, ledger) in its own home folder under
<folder>; only the market events are controlled (TESTCO / TESTTHIN, the engine test strategy's instruments, on NSE
session 2026-11-16). Nothing here is a research result: the test strategy is a fixed rule for exercising the engine.
"""

import datetime as _dt
import json
import shutil
from pathlib import Path

from .. import calendar as cal
from ..paper.models import OrderRequest, Quote
from . import models as MD
from .engine import Engine, SimClock, load_config
from .oms import instrument_for
from .service import Service, send_control

DAY = _dt.date(2026, 11, 16)
CAPITAL = 100000.0


def at(h, m, s=0):
    return _dt.datetime(DAY.year, DAY.month, DAY.day, h, m, s, tzinfo=cal.ist())


def ev(n, h, m, s, price, volume, sym="TESTCO"):
    return MD.MarketEvent("demo-%s-%03d" % (sym, n), "controlled", sym, "QUOTE", at(h, m, s), float(price), volume, sector="TEST")


def _fresh(root, name):
    home = Path(root) / name
    if home.exists():
        shutil.rmtree(home)
    home.mkdir(parents=True)
    return home


def _open(home, cfg=None):
    e = Engine(home, cfg or load_config(), SimClock())
    if e.broker.state.capital is None:
        e.init_capital(CAPITAL, at(9, 0))
    return e


def _entries(e):
    return [o for o in e.state.orders.values() if o.role == "entry"]


def _orders(e, role="entry"):
    return {o.order_id: {"state": o.state, "role": o.role, "condition": o.condition, "type": o.order_type,
                         "trigger": o.trigger, "side": o.side, "qty": o.qty, "filled": o.filled, "avg": o.avg_price,
                         "history": [h["state"] for h in o.history], "reasons": o.reasons} for o in e.state.orders.values() if role is None or o.role == role}


def _book(e):
    s = e.snapshot()
    return {k: s[k] for k in ("cash", "realized", "costs", "positions", "pnl_by_day", "kill_switch", "orders_total", "signals_total",
                              "events_total", "ledger_events")}


def lifecycle(root):
    """Steps 1-16: start, event, signal, risk, order, broker, fill, position, cash and P&L, ledger, stop, restart,
    recovery, replay without duplicates; then the exit and realized P&L."""
    home = _fresh(root, "lifecycle")
    cfg = load_config()
    _open(home, cfg).broker.ledger.close()
    first = [ev(1, 10, 0, 0, 100.0, 5000), ev(2, 10, 0, 5, 101.5, 10000), ev(3, 10, 0, 10, 101.6, 12000)]
    svc = Service(home, cfg, mode="replay", clock=SimClock())
    results = svc.run_events(first)
    e = svc.engine
    out = {"events": results, "after_first_run": _book(e), "orders": _orders(e), "exit_orders": _orders(e, "exit"),
           "orders_before_replay": len(e.state.orders)}
    sig = next(iter(e.state.signals.values()))
    out["signal"] = {k: sig[k] for k in ("signal_id", "strategy", "instrument_id", "side", "qty", "reason", "stop_loss", "test")}
    fill = next(iter(e.broker.ledger.events("fill")))
    out["fill"] = fill["payload"]
    out["ledger_kinds"] = [x["kind"] for x in e.broker.ledger.events()]
    out["reconcile_first_run"] = e.reconcile()
    e.broker.ledger.close()
    # restart: a new process would do exactly this
    svc2 = Service(home, cfg, mode="replay", clock=SimClock())
    replay = svc2.run_events(first)                        # the same events again
    e2 = svc2.engine
    out["after_restart"] = _book(e2)
    out["replay_results"] = [r.get("reason") for r in replay]
    def same(k):
        a, b = out["after_first_run"][k], out["after_restart"][k]
        if k == "positions":                      # after a restart the mark comes from the last recorded event, not a live quote
            a, b = ({i: {x: y for x, y in p.items() if x != "mark_source"} for i, p in d.items()} for d in (a, b))
        return a == b
    out["recovered_equal"] = {k: same(k) for k in ("cash", "realized", "costs", "positions")}
    out["fills_after_replay"] = sum(1 for _ in e2.broker.ledger.events("fill"))
    out["orders_after_replay"] = len(e2.state.orders)
    out["entries_after_replay"] = len(_entries(e2))
    e2.broker.ledger.close()
    # the exit: the price falls through the sell level, the position closes, P&L is realized
    svc3 = Service(home, cfg, mode="replay", clock=SimClock())
    svc3.run_events([ev(4, 10, 1, 0, 98.8, 20000), ev(5, 10, 1, 5, 98.7, 22000)])
    e3 = svc3.engine
    out["after_exit"] = _book(e3)
    out["orders_final"] = _orders(e3, None)
    out["reconcile_final"] = e3.reconcile()
    out["ledger_intact"] = e3.broker.ledger.verify() == []
    e3.broker.ledger.close()
    return out


def risk_rejection(root):
    home = _fresh(root, "risk_rejection")
    cfg = load_config()
    cfg["risk"]["max_order_qty"] = 10
    e = _open(home, cfg)
    e.start("demo")
    e.process(ev(1, 10, 0, 0, 101.5, 10000))
    o = _entries(e)[0]
    r = {"state": o.state, "reasons": o.reasons, "fills": sum(1 for _ in e.broker.ledger.events("fill"))}
    e.broker.ledger.close()
    return r


def broker_rejection(root):
    """The broker's portfolio limits refuse an order the engine gate passed (order size against volume)."""
    home = _fresh(root, "broker_rejection")
    e = _open(home)
    e.start("demo")
    e.process(ev(1, 10, 0, 0, 101.5, 600))                  # 50 units are 8 % of 600 traded: over the 5 % participation limit
    o = next(iter(e.state.orders.values()))
    r = {"state": o.state, "reasons": o.reasons, "decisions": [(d["layer"], d["approved"]) for d in e.state.decisions]}
    e.broker.ledger.close()
    return r


def venue_rejection(root):
    """Accepted, then refused by the venue (an exchange or broker RMS rejection after acceptance)."""
    home = _fresh(root, "venue_rejection")
    e = _open(home)
    e.start("demo")
    e.process(ev(1, 10, 0, 0, 101.5, 10000))
    oid = next(iter(e.state.orders))
    e.broker.exchange_reject(oid, "venue: price band", at(10, 0, 1))
    e.process(ev(2, 10, 0, 5, 101.6, 12000))
    o = e.state.orders[oid]
    r = {"state": o.state, "history": [h["state"] for h in o.history], "fills": sum(1 for _ in e.broker.ledger.events("fill"))}
    e.broker.ledger.close()
    return r


def thin_liquidity(root):
    """No volume information, then too little: nothing fills; the order is cancelled when it is too old."""
    home = _fresh(root, "thin_liquidity")
    cfg = load_config()
    cfg["execution"]["max_order_age_seconds"] = 60
    e = _open(home, cfg)
    e.start("demo")
    # TESTCO: the prints after the order carry no volume (liquidity is never assumed); TESTTHIN: volume is known, but only
    # 5 and then 3 more units trade (10 % of that is no whole unit). Both orders are cancelled unfilled at 60 s.
    e.process(ev(1, 10, 0, 0, 101.5, 10000))
    e.process(ev(1, 10, 0, 1, 101.5, 10000, "TESTTHIN"))
    e.process(ev(2, 10, 0, 5, 101.6, None))
    e.process(ev(2, 10, 0, 6, 101.5, 10005, "TESTTHIN"))
    no_volume_mid = [o.state for o in e.state.orders.values()]
    e.process(ev(3, 10, 2, 0, 98.0, None))                  # past the orders' age; below the buy level, so no new signal
    e.process(ev(3, 10, 2, 1, 98.0, 10008, "TESTTHIN"))
    out = [{"instrument": o.instrument_id, "state": o.state, "filled": o.filled, "qty": o.qty,
            "history": [h["state"] for h in o.history], "why": o.history[-1]["reason"]} for o in e.state.orders.values()]
    r = {"orders": out, "states_while_waiting": no_volume_mid, "fills": sum(1 for _ in e.broker.ledger.events("fill")),
         "positions": {k: v["qty"] for k, v in e.broker.state.open_positions().items()}}
    e.broker.ledger.close()
    return r


def partial_fill(root):
    home = _fresh(root, "partial_fill")
    e = _open(home)
    e.start("demo")
    e.process(ev(1, 10, 0, 0, 101.5, 10000))
    e.process(ev(2, 10, 0, 5, 101.6, 10300))                # 300 traded since: 10 % = 30 of 50
    mid = next(iter(e.state.orders.values()))
    mid_state, mid_filled = mid.state, mid.filled
    e.process(ev(3, 10, 0, 10, 101.7, 11000))               # 700 more: the remaining 20 fill
    o = next(iter(e.state.orders.values()))
    r = {"after_first_quote": (mid_state, mid_filled), "final": (o.state, o.filled), "avg": o.avg_price,
         "history": [h["state"] for h in o.history], "position": e.broker.state.positions["TESTCO"]["qty"],
         "fills": [f["payload"]["qty"] for f in e.broker.ledger.events("fill")], "reconcile": e.reconcile()}
    e.broker.ledger.close()
    return r


def duplicates_and_bad_events(root):
    home = _fresh(root, "duplicates")
    e = _open(home)
    e.start("demo")
    a = e.process(ev(1, 10, 0, 0, 101.5, 10000))
    again = e.process(ev(1, 10, 0, 0, 101.5, 10000))        # the same event id
    second = e.process(MD.MarketEvent("demo-TESTCO-002b", "controlled", "TESTCO", "QUOTE", at(10, 0, 1), 101.7, 10050, sector="TEST"))
    old = e.process(MD.MarketEvent("demo-TESTCO-003", "controlled", "TESTCO", "QUOTE", at(9, 59, 0), 101.0, 9000, sector="TEST"))
    bad = e.process(MD.MarketEvent("demo-TESTCO-004", "controlled", "TESTCO", "QUOTE", at(10, 0, 2), -5.0, 9000, sector="TEST"))
    r = {"first": a["signals"], "same_event_again": again["reason"], "while_order_working": second["notes"],
         "out_of_order": old["reason"], "invalid": bad["reason"], "orders": len(_entries(e)), "signals": len(e.state.signals)}
    e.broker.ledger.close()
    return r


def stale_event(root):
    """A running engine on the wall clock refuses an event printed long before now."""
    home = _fresh(root, "stale")
    e = _open(home)
    e.start("demo")
    r = e.process(ev(1, 10, 0, 0, 101.5, 10000), now=at(10, 5, 0))
    out = {"reason": r["reason"], "orders": len(e.state.orders), "marked": e.broker.mark("TESTCO")}
    e.broker.ledger.close()
    return out


def kill_switch(root):
    home = _fresh(root, "kill_switch")
    e = _open(home)
    e.start("demo")
    e.kill("demo: manual stop", at(9, 59, 0))
    e.process(ev(1, 10, 0, 0, 101.5, 10000))
    o = next(iter(e.state.orders.values()))
    blocked = {"state": o.state, "reasons": o.reasons}
    problems = e.resume("demo: checks done", at(10, 0, 30))
    e.process(ev(2, 10, 1, 0, 101.4, 11000))
    e.process(ev(3, 10, 1, 5, 101.5, 12000))
    after = [x.state for x in _entries(e)]
    r = {"while_killed": blocked, "resume_problems": problems, "after_resume": after,
         "kill_events": [x["kind"] for x in e.broker.ledger.events() if x["kind"].startswith("kill")]}
    e.broker.ledger.close()
    return r


def interrupted(root):
    """A crash between the risk approval and the broker (order RISK_APPROVED, never sent), and a crash between the broker's
    acceptance and the OMS record (accepted, OMS still RISK_APPROVED). The next start finishes both, without a second order."""
    home = _fresh(root, "interrupted")
    cfg = load_config()
    e = _open(home, cfg)
    e.start("demo")
    e.process(ev(1, 10, 0, 0, 100.0, 5000))
    e.process(ev(1, 10, 0, 0, 100.0, 5000, "TESTTHIN"))
    for sym, n in (("TESTCO", 2), ("TESTTHIN", 2)):          # what process() does, cut short
        sig = MD.Signal("engine_test_threshold", sym, "BUY", "demo-%s-%03d" % (sym, n), at(10, 0, 5), "crash test",
                        stop_loss=99.0, qty=50, test=True, sector="TEST")
        e.record(at(10, 0, 5), "engine_signal", **sig.to_dict())
        o, _ = e.oms.create(at(10, 0, 5), sig, 50)
        e.oms.approve(at(10, 0, 5), o, ["crash test"])
        if sym == "TESTTHIN":                                # the broker accepted it; the process died before the OMS knew
            e.broker.on_quote(Quote(sym, at(10, 0, 5), 101.5, volume=10000), at(10, 0, 5))
            e.broker.submit(OrderRequest(o.order_id, instrument_for(sym, "TEST"), "BUY", 50, stop_loss=99.0,
                                         strategy="engine_test_threshold"), at(10, 0, 5))
    before = {o.order_id: o.state for o in e.state.orders.values()}
    e.broker.ledger.close()                                  # the "crash"
    e2 = _open(home, cfg)
    rec = e2.start("demo")
    e2.process(ev(3, 10, 0, 10, 101.6, 12000))
    e2.process(ev(4, 10, 0, 15, 101.7, 14000))
    e2.process(ev(3, 10, 0, 10, 101.6, 12000, "TESTTHIN"))
    after = {o.order_id: (o.state, o.filled) for o in _entries(e2)}
    r = {"before_crash": before, "recovery": rec, "after": after, "broker_entry_orders": sum(1 for o in _entries(e2) if o.order_id in e2.broker.state.orders),
         "broker_orders": len(e2.broker.state.orders), "exit_orders": _orders(e2, "exit"),
         "reconcile": e2.reconcile()}
    e2.broker.ledger.close()
    return r


def control_stop(root):
    """The stop command a running engine receives through its inbox, between events."""
    home = _fresh(root, "control")
    _open(home).broker.ledger.close()
    svc = Service(home, load_config(), mode="replay", clock=SimClock())
    events = [ev(1, 10, 0, 0, 100.0, 5000), ev(2, 10, 0, 5, 100.5, 6000), ev(3, 10, 0, 10, 100.6, 7000)]

    def gen():
        yield events[0]
        send_control(home, "stop", reason="demo")
        yield events[1]
        yield events[2]
    out = svc.run_events(gen())
    status = json.loads((home / "engine_status.json").read_text(encoding="utf-8"))
    r = {"processed": len(out), "state": status["state"], "lock_released": not (home / "engine.lock").exists()}
    svc.engine.broker.ledger.close()
    return r


SCENARIOS = [("lifecycle", lifecycle), ("risk_rejection", risk_rejection), ("broker_rejection", broker_rejection),
             ("venue_rejection", venue_rejection), ("thin_liquidity", thin_liquidity), ("partial_fill", partial_fill),
             ("duplicates_and_bad_events", duplicates_and_bad_events), ("stale_event", stale_event),
             ("kill_switch", kill_switch), ("interrupted", interrupted), ("control_stop", control_stop)]


def run(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    report = {}
    for name, fn in SCENARIOS:
        report[name] = fn(root)
    (root / "demo_report.json").write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")
    return report


__all__ = ["run", "SCENARIOS"]
