"""The offline acceptance demonstration: a synthetic Kotak recording (fixtures.py) through the whole intraday pipeline,
then the same recording through a crash and a restart, then a stale-data refusal at the risk layer. No network, no
credentials, its own folders. -> a report dict; each acceptance criterion is checked, not just printed."""

import datetime as _dt
import json
import logging
import tempfile
from pathlib import Path
from unittest import mock

from ..engine.models import MarketEvent, Signal
from . import fixtures as FX
from .runtime import InstrumentMaster, IntradayRuntime


def summary(rt):
    e = rt.engine
    return {"signals": sorted(e.state.signals), "orders": sorted((o.order_id, o.state, o.filled, o.avg_price) for o in e.state.orders.values()),
            "fills": [(f["payload"]["instrument"], f["payload"]["side"], f["payload"]["qty"], f["payload"]["price"], f["at"])
                      for f in e.broker.ledger.events("fill")],
            "pnl": {k: v for k, v in e.snapshot(rt.now).items() if k in ("cash", "realized", "costs", "equity")},
            "candles": sorted(rt.store.known), "positions": {k: v["qty"] for k, v in e.broker.state.open_positions().items()}}


def run(home, feed_home, paths, start=None):
    rt = IntradayRuntime(home, InstrumentMaster.from_journal_home(feed_home, FX.DAY))
    rt.start(start or FX.at(9, 10))
    rt.replay(paths)
    rt.finish(rt.now, upto=rt.builder.market_time)
    return rt


def demonstrate(out=None):
    """-> the report. Logging is quiet while it runs and restored afterwards (it never changes the caller's logging)."""
    previous = logging.root.manager.disable
    logging.disable(logging.CRITICAL)
    try:
        return _demonstrate(out)
    finally:
        logging.disable(previous)


def _demonstrate(out=None):
    out = Path(out or tempfile.mkdtemp(prefix="intraday_demo_"))
    feed = out / "feed"
    paths = FX.write_recording(feed)
    rep = {"folder": str(out), "journals": [p.name for p in paths], "criteria": {}}
    C = rep["criteria"]

    # ---------------------------------------------------------------- A: the whole recording, one uninterrupted run
    a = run(out / "A_uninterrupted", feed, paths)
    t = a.telemetry()
    e = a.engine
    norm = sorted((out / "A_uninterrupted" / "normalized" / FX.DAY.isoformat()).glob("*.jsonl"))
    lines = [json.loads(x) for f in norm for x in f.read_text(encoding="utf-8").splitlines()]
    rejected = {}
    for x in lines:
        if x.get("status") == "rejected":
            k = x["reason"].split(":")[0]
            rejected[k] = rejected.get(k, 0) + 1
    C["1 raw frames decoded"] = {"ok": t["feed"]["frames"] > 0 and not t["feed"]["decode_problems"] and len(lines) > 1000,
                                 "frames": t["feed"]["frames"], "ticks": len(lines), "decode_problems": t["feed"]["decode_problems"],
                                 "every tick traced to": lines[0]["source"]}
    c1 = json.loads((out / "A_uninterrupted" / "candles" / ("%s.jsonl" % FX.DAY)).read_text(encoding="utf-8").splitlines()[0])
    expect = FX.minutes_testco()[FX.at(9, 15)]
    first_testco = [json.loads(x) for x in (out / "A_uninterrupted" / "candles" / ("%s.jsonl" % FX.DAY)).read_text(encoding="utf-8").splitlines()
                    if '"TESTCO"' in x and '"1m"' in x][0]
    C["2 validated ticks make correct candles"] = {
        "ok": (first_testco["open"], first_testco["high"], first_testco["low"], first_testco["close"]) == expect
        and first_testco["volume"] == 1200 and rejected.get("duplicate") == 1 and rejected.get("malformed") == 1
        and rejected.get("unknown instrument") == 1 and t["candles"]["late"] > 0,
        "first TESTCO 1m candle": {k: first_testco[k] for k in ("start", "open", "high", "low", "close", "volume", "trades")},
        "scripted": expect, "built": t["candles"]["built"], "rejected ticks": rejected, "late ticks": t["candles"]["late"],
        "stale (never quoted)": t["ticks"]["validator"].get("stale")}
    sigs = [s for s in e.state.signals.values()]
    breakout = [s for s in sigs if s["strategy"] == "intraday_test_breakout"]
    C["3 candles trigger a compatible strategy"] = {
        "ok": len(breakout) == 3 and all(s.get("price") and s.get("data_quality") == "ok" for s in breakout)
        and "intraday_orb" in e.strategies and all("daily" in r or "registry intraday" in r or "disabled" in r for r in a.excluded.values()),
        "signals": [{k: s.get(k) for k in ("strategy", "instrument_id", "ts", "price", "data_quality", "reason")} for s in sigs],
        "loaded": sorted(e.strategies), "excluded (daily or unapproved registry intraday)": len(a.excluded)}
    orb = [o for o in e.state.orders.values() if o.strategy == "intraday_orb"]
    entries = [o for o in e.state.orders.values() if o.strategy == "intraday_test_breakout" and o.role == "entry"]
    C["4 risk accepts or rejects correctly"] = {
        "ok": bool(orb) and all(o.state == "REJECTED" for o in orb) and all(o.state == "FILLED" for o in entries),
        "rejected": [(o.order_id, (o.reasons or [""])[0]) for o in orb], "accepted": [o.order_id for o in entries]}
    C["5 a permitted test signal makes a paper order"] = {"ok": len(entries) == 3,
                                                         "orders": [(o.order_id, o.instrument_id, o.qty, o.order_type, o.product) for o in entries]}
    fills = list(e.broker.ledger.events("fill"))
    thin = [f["payload"] for f in fills if f["payload"]["instrument"] == "TESTTHIN"]
    C["6 fills by the intraday execution model"] = {
        "ok": len(thin) == 2 and all(f["payload"].get("quote_ts") for f in fills),
        "fills": [(f["payload"]["instrument"], f["payload"]["side"], f["payload"]["qty"], f["payload"]["price"], f["at"][11:19],
                   f["payload"].get("costs")) for f in fills],
        "partial": "TESTTHIN's 20 filled as %s against a 100-share ask" % [x["qty"] for x in thin]}
    exits = [o for o in e.state.orders.values() if o.role == "exit"]
    managed = e.exits.view()
    C["7 protective exit management"] = {
        "ok": any(o.condition == "target" and o.state == "FILLED" for o in exits)
        and any(o.condition == "stop" and o.state == "FILLED" for o in exits)
        and all(v["protected"] for v in managed.values()),
        "exits": [(o.instrument_id, o.condition, o.order_type, o.trigger, o.state, o.avg_price) for o in exits],
        "open positions protected": {k: (v.get("stop"), v["protected"]) for k, v in managed.items()}}
    snap = e.snapshot(a.now)
    cash_check = round(100000 - sum((1 if f["payload"]["side"] == "BUY" else -1) * f["payload"]["qty"] * f["payload"]["price"]
                                    + f["payload"]["costs"] for f in fills), 2)
    C["8 P&L, costs and ledger reconcile"] = {
        "ok": not e.reconcile() and not e.broker.ledger.verify() and abs(cash_check - snap["cash"]) < 0.01,
        "cash": snap["cash"], "cash from fills": cash_check, "realized": snap["realized"], "costs": snap["costs"],
        "unrealized": snap["unrealized"], "equity": snap["equity"], "reconcile": e.reconcile() or "clean",
        "ledger": "%d events, hash chain %s" % (e.broker.ledger.seq, "intact" if not e.broker.ledger.verify() else "BROKEN")}
    ref = summary(a)
    a.close()

    # ---------------------------------------------------------------- B: killed after the first journal, restarted
    b = run(out / "B_restart", feed, paths[:1])
    b.close()                                                          # the process ends here
    b = run(out / "B_restart", feed, paths, start=FX.at(9, 42, 20))    # restart: today's journals replayed, then on
    dup = b.engine.stats["duplicates"]
    same_b = summary(b) == ref
    b.close()
    # ---------------------------------------------------------------- C: killed in the middle of an entry's fill
    c_home = out / "C_crash_mid_fill"
    c = IntradayRuntime(c_home, InstrumentMaster.from_journal_home(feed, FX.DAY))
    c.start(FX.at(9, 10))
    real = c.engine.broker.on_quote
    state = {"n": 0}

    def dies_on_first_fill(q, now=None, match=True):
        """The process dies on the print that would fill the 09:22 TESTCO entry: the event is received, not executed."""
        working = [o for o in c.engine.state.open_orders() if o.instrument_id == "TESTCO" and o.role == "entry"]
        if match and working and q.instrument_id == "TESTCO" and state["n"] == 0:
            state["n"] = 1
            raise SystemExit("killed while filling the 09:22 entry")
        return real(q, now, match)
    try:
        with mock.patch.object(c.engine.broker, "on_quote", side_effect=dies_on_first_fill):
            c.replay(paths)
    except SystemExit:
        pass
    incomplete = dict(c.engine.state.incomplete)
    c.close()
    c = run(c_home, feed, paths, start=FX.at(9, 22, 8))
    e_c = c.engine
    resumed = e_c.stats["resumed"]
    mism = len(c.store.mismatches)
    c_fills = list(e_c.broker.ledger.events("fill"))
    over = [o.order_id for o in e_c.state.orders.values() if o.filled > o.qty]
    per_order = {}
    for f in c_fills:
        per_order[f["payload"]["client_order_id"]] = per_order.get(f["payload"]["client_order_id"], 0) + f["payload"]["qty"]
    entries_c = sorted(o.order_id for o in e_c.state.orders.values() if o.role == "entry")
    from ..engine.models import order_id_for
    entries_a = sorted(order_id_for(sid) for sid in ref["signals"])
    checks_c = {"no order over-filled": not over, "same signals": sorted(e_c.state.signals) == ref["signals"],
                "same entry orders": entries_c == entries_a, "same number of fills": len(c_fills) == len(ref["fills"]),
                "reconciled": not e_c.reconcile(), "ledger intact": not e_c.broker.ledger.verify()}
    no_dup_c = all(checks_c.values())
    first_c = [f for f in c_fills if f["payload"]["instrument"] == "TESTCO"][0]
    c.close()
    C["9 a restart duplicates nothing"] = {
        "ok": same_b and dup > 0 and no_dup_c and resumed >= 1 and mism == 0 and not incomplete.get("x"),
        "killed after journal 1, restarted": {"identical to the uninterrupted run": same_b,
                                              "events refused as already processed": dup},
        "killed mid-fill, restarted": {
            "no event, order or fill duplicated": no_dup_c, "checks": checks_c, "event left incomplete by the kill": len(incomplete),
            "resumed": resumed, "candle store mismatches": mism,
            "by design": "the interrupted print only marks on resume (it may have matched before the kill), so the entry "
                         "filled on the next print: %s at %s instead of 100.89 at 09:22:07" % (
                             first_c["payload"]["price"], first_c["at"][11:19])}}

    # ---------------------------------------------------------------- D: stale data refuses new risk at every layer
    d = run(out / "D_stale", feed, paths)
    notes = [x["payload"]["reason"] for x in d.engine.broker.ledger.events("engine_signal_suppressed")]
    blocked = {"feed_outage": sum("feed_outage" in n for n in notes), "stale_ticks": sum("stale_ticks" in n for n in notes),
               "no fresh quote": sum("no fresh quote" in n for n in notes)}
    late = d.now + _dt.timedelta(seconds=90)                           # 90 s after the last quote of anything
    ev = MarketEvent("C|1m|TESTCO|late-probe", "replay", "TESTCO", "CANDLE", late, 102.0, 1000, open=101.9, high=102.1, low=101.8,
                     sector="TEST", timeframe="1m")
    d.engine.process(ev)                                               # a candle event, nothing fills on it
    sig = Signal("intraday_test_breakout", "TESTCO", "BUY", ev.event_id, late, "probe: a signal with no fresh quote",
                 stop_loss=101.5, qty=5, product="MIS", test=True, sector="TEST")
    o = d.engine._on_signal(sig, ev, late)
    C["10 invalid or stale data prevents new risk"] = {
        "ok": blocked["feed_outage"] > 0 and blocked["stale_ticks"] > 0 and o is not None and o.state == "REJECTED",
        "strategy refusals": blocked, "risk-layer refusal of an order 90 s after the last quote": (o.state, o.reasons) if o else None}
    d.close()
    rep["passed"] = all(v["ok"] for v in C.values())
    return rep


def text(rep):
    L = ["INTRADAY PAPER PIPELINE: offline acceptance on a synthetic Kotak recording (%s)" % ", ".join(rep["journals"]),
         "folder: %s" % rep["folder"], ""]
    for k, v in rep["criteria"].items():
        L.append("%s  %s" % ("PASS" if v["ok"] else "FAIL", k))
        for kk, vv in v.items():
            if kk != "ok":
                L.append("        %s: %s" % (kk, json.dumps(vv, default=str)[:600]))
    L.append("")
    L.append("ALL %d CRITERIA PASS" % len(rep["criteria"]) if rep["passed"] else "NOT ALL CRITERIA PASS")
    return "\n".join(L)
