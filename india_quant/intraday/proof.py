"""Proof harnesses for the intraday paper runtime: crash injection at every lifecycle boundary, an independent candle
oracle, and a full-session performance run. Offline only (synthetic Kotak-format recordings), each in its own folders.

crash_matrix()  for each injection point: run the synthetic recording until the process "dies" there (SystemExit, which
                no layer catches), start a new runtime on the same home, replay every journal, settle the session, and
                check the invariants against an uninterrupted reference run:
                  no duplicated signal, order or fill; no order over-filled; no lost position (broker positions = the
                  fills); cash = capital - fills - costs; hash chain intact; reconciliation clean; every reference
                  candle present and identical (none silently skipped); the session settled once; health never "ok"
                  while a position has no working protective exit.
                Where the restarted run's prices differ (an interrupted print only marks when resumed, so a fill moves
                to the next print), the difference is reported, not hidden.
candle_oracle() recompute every candle from the normalized log alone (accepted, non-late trades), with no code shared with
                the candle engine, and compare with the stored candles: no invented price or volume.
performance()   a realistic full session (09:00-15:40, N instruments, one touch-line update a second each): journal size,
                recorder-report time and peak memory, and the runtime's sustained throughput on a slice of it.
"""

import datetime as _dt
import json
import logging
import shutil
import tempfile
import time
from pathlib import Path
from unittest import mock

from .. import calendar as cal
from ..broker import journal as J
from . import fixtures as FX
from . import runtime as RTM
from .runtime import InstrumentMaster, IntradayRuntime


class Killed(SystemExit):
    pass


def _rt(home, feed):
    return IntradayRuntime(home, InstrumentMaster.from_journal_home(feed, FX.DAY))


def _full(home, feed, paths, start):
    rt = _rt(home, feed)
    rt.start(start)
    rt.replay(paths)
    rt.finish(rt.now)                                  # upto the session close: the books are settled
    return rt


def facts(rt):
    """What the invariants are checked on."""
    e = rt.engine
    led = list(e.broker.ledger.events())
    sig_records = {}
    created = {}
    for x in led:
        if x["kind"] == "engine_signal":
            sig_records[x["payload"]["signal_id"]] = sig_records.get(x["payload"]["signal_id"], 0) + 1
        if x["kind"] == "engine_order_created":
            created[x["payload"]["order_id"]] = created.get(x["payload"]["order_id"], 0) + 1
    fills = [x for x in led if x["kind"] == "fill"]
    fill_keys = {}
    for f in fills:
        k = (f["payload"]["client_order_id"], f["payload"].get("quote_ts"), f["payload"]["qty"], f["payload"]["price"])
        fill_keys[k] = fill_keys.get(k, 0) + 1
    pos_from_fills = {}
    cash = e.broker.state.capital
    for f in fills:
        p = f["payload"]
        sgn = 1 if p["side"] == "BUY" else -1
        pos_from_fills[p["instrument"]] = pos_from_fills.get(p["instrument"], 0) + sgn * p["qty"]
        cash -= sgn * p["qty"] * p["price"] + p["costs"]
    tel = rt.telemetry()
    managed = e.exits.view()
    return {
        "signals": sorted(e.state.signals), "duplicate_signal_records": {k: v for k, v in sig_records.items() if v > 1},
        "orders": sorted((o.order_id, o.role, o.state, o.filled) for o in e.state.orders.values()),
        "duplicate_order_creations": {k: v for k, v in created.items() if v > 1},
        "over_filled": [o.order_id for o in e.state.orders.values() if o.filled > o.qty],
        "fills": [(f["payload"]["instrument"], f["payload"]["side"], f["payload"]["qty"], f["payload"]["price"], f["at"][11:23])
                  for f in fills],
        "duplicate_fills": {str(k): v for k, v in fill_keys.items() if v > 1},
        "positions": {k: v["qty"] for k, v in e.broker.state.open_positions().items()},
        "positions_from_fills": {k: v for k, v in pos_from_fills.items() if v},
        "cash": round(e.broker.state.cash, 2), "cash_from_fills": round(cash, 2),
        "ledger_problems": e.broker.ledger.verify(), "reconcile": e.reconcile(),
        "candles": dict(rt.store.known), "candle_mismatches": len(rt.store.mismatches),
        "sessions_done": sum(1 for x in led if x["kind"] == "engine_session_done"),
        "unprotected": sorted(k for k, v in managed.items() if not v["protected"]),
        "health": tel["health"],
    }


def invariants(f, ref):
    """-> {check: bool}."""
    missing = sorted(set(ref["candles"]) - set(f["candles"]))
    differ = sorted(k for k in ref["candles"] if k in f["candles"] and f["candles"][k] != ref["candles"][k])
    return {
        "no duplicated signal": not f["duplicate_signal_records"],
        "no duplicated order": not f["duplicate_order_creations"],
        "no duplicated fill": not f["duplicate_fills"],
        "no order over-filled": not f["over_filled"],
        "no lost position (positions = fills)": f["positions"] == f["positions_from_fills"],
        "cash = capital - fills - costs": abs(f["cash"] - f["cash_from_fills"]) < 0.01,
        "hash chain intact": not f["ledger_problems"],
        "reconciliation clean": not f["reconcile"],
        "no completed candle skipped or changed": not missing and not differ and not f["candle_mismatches"],
        "session settled exactly once": f["sessions_done"] == 1,
        "unprotected never reported healthy": not f["unprotected"] or f["health"]["status"] != "ok",
        "same signals as uninterrupted": f["signals"] == ref["signals"],
    }


# ---------------------------------------------------------------- the injection points

def _after(obj, name, when, label):
    """Wrap obj.name: call it, then die (once) when when(args, kwargs, result) is true."""
    real = getattr(obj, name)
    state = {"done": False}

    def wrapper(*a, **k):
        r = real(*a, **k)
        if not state["done"] and when(a, k, r):
            state["done"] = True
            raise Killed(label)
        return r
    return mock.patch.object(obj, name, side_effect=wrapper)


def _before(obj, name, when, label):
    real = getattr(obj, name)
    state = {"done": False}

    def wrapper(*a, **k):
        if not state["done"] and when(a, k):
            state["done"] = True
            raise Killed(label)
        return real(*a, **k)
    return mock.patch.object(obj, name, side_effect=wrapper)


ENTRY = FX.at(9, 22, 2)                                # the frame that completes the 09:21 breakout candle


def injection_points():
    """-> [(name, setup(rt) -> context manager)]: the process dies at that point, once."""
    def testco_entry_working(rt):
        return any(o.instrument_id == "TESTCO" and o.role == "entry" for o in rt.engine.state.open_orders())

    return [
        ("after receiving a tick (before normalizing it)", lambda rt: _before(
            RTM, "normalize", lambda a, k: a[1] >= int(ENTRY.timestamp() * 1e9), "received")),
        ("after normalizing a tick (before validating it)", lambda rt: _before(
            rt.validator, "check", lambda a, k: a[0].recv >= ENTRY, "normalized")),
        ("during candle construction", lambda rt: _after(
            rt.builder, "add", lambda a, k, r: a[0].exchange_time >= FX.at(9, 22), "building a candle")),
        ("after a candle is persisted (before the engine sees it)", lambda rt: _after(
            rt.store, "add", lambda a, k, r: a[0].instrument == "TESTCO" and a[0].start == FX.at(9, 21) and a[0].timeframe == "1m",
            "candle persisted")),
        ("after strategy evaluation (before its signal is recorded)", lambda rt: _after(
            rt.engine.strategies["intraday_test_breakout"], "evaluate", lambda a, k, r: bool(r[0]), "evaluated")),
        ("after signal recording (before the order)", lambda rt: _after(
            rt.engine, "record", lambda a, k, r: a[1] == "engine_signal", "signal recorded")),
        ("after order creation (before risk)", lambda rt: _after(
            rt.engine.oms, "create", lambda a, k, r: r[1] and r[0].role == "entry", "order created")),
        ("after risk approval (before the broker)", lambda rt: _after(
            rt.engine.oms, "approve", lambda a, k, r: True, "approved")),
        ("during a partial fill (one part of TESTTHIN's entry booked)", lambda rt: _after(
            rt.engine.broker, "_emit", lambda a, k, r: a[1] == "fill" and k.get("instrument") == "TESTTHIN", "partial fill")),
        ("after a fill, before the OMS publishes it", lambda rt: _before(
            rt.engine.oms, "sync", lambda a, k: any(f["payload"]["instrument"] == "TESTCO"
                                                    for f in rt.engine.broker.ledger.events("fill")), "fill unpublished")),
        ("during an exit (exit order sent, not yet filled)", lambda rt: _after(
            rt.engine.exits, "_send", lambda a, k, r: a[1] == "target", "exit sent")),
        ("during end-of-session settlement", lambda rt: _before(
            rt.engine, "close_session", lambda a, k: True, "settlement")),
    ]


def crash_matrix(out=None):
    previous = logging.root.manager.disable
    logging.disable(logging.CRITICAL)
    try:
        return _crash_matrix(out)
    finally:
        logging.disable(previous)


def _crash_matrix(out):
    out = Path(out or tempfile.mkdtemp(prefix="intraday_crash_"))
    feed = out / "feed"
    paths = FX.write_recording(feed)
    ref_rt = _full(out / "reference", feed, paths, FX.at(9, 10))
    ref = facts(ref_rt)
    ref_rt.close()
    rows = []
    for k, (name, setup) in enumerate(injection_points()):
        home = out / ("case%02d" % k)
        rt = _rt(home, feed)
        rt.start(FX.at(9, 10))
        died, where = False, None
        try:
            with setup(rt):
                rt.replay(paths)
                rt.finish(rt.now)
        except Killed as e:
            died, where = True, rt.now
        incomplete = dict(rt.engine.state.incomplete)
        rt.close()
        rt = _full(home, feed, paths, (where or FX.at(10, 0)) + _dt.timedelta(seconds=1))
        f = facts(rt)
        rt.close()
        inv = invariants(f, ref)
        same = {key: f[key] == ref[key] for key in ("orders", "fills", "positions", "cash")}
        diff = None
        if not same["fills"]:
            diff = {"reference": [x for x in ref["fills"] if x not in f["fills"]], "restarted": [x for x in f["fills"] if x not in ref["fills"]]}
        rows.append({"point": name, "died": died, "at": where.isoformat() if where else None,
                     "incomplete_events_at_kill": len(incomplete), "invariants": inv, "all_hold": all(inv.values()),
                     "identical_to_uninterrupted": same, "fill_differences": diff})
    return {"folder": str(out), "reference": {k: ref[k] for k in ("fills", "positions", "cash")}, "cases": rows,
            "passed": all(r["died"] and r["all_hold"] for r in rows)}


def crash_text(rep):
    L = ["CRASH MATRIX: %d injection points, synthetic recording (%s)" % (len(rep["cases"]), rep["folder"])]
    for r in rep["cases"]:
        bad = [k for k, v in r["invariants"].items() if not v]
        L.append("%s  %-62s died %s%s" % ("PASS" if r["died"] and r["all_hold"] else "FAIL", r["point"],
                                         (r["at"] or "-")[11:19], ("  FAILED: %s" % bad) if bad else ""))
        if not all(r["identical_to_uninterrupted"].values()):
            L.append("        differs from the uninterrupted run in %s: %s" % (
                [k for k, v in r["identical_to_uninterrupted"].items() if not v], json.dumps(r["fill_differences"])[:400]))
    L.append("ALL INVARIANTS HOLD AT EVERY POINT" if rep["passed"] else "NOT ALL INVARIANTS HOLD")
    return "\n".join(L)


# ---------------------------------------------------------------- the candle oracle

def candle_oracle(home, day=FX.DAY, open_=None, close=None, upto=None):
    """Rebuild 1/5/15-minute OHLCV from the normalized log alone and compare with the stored candles. -> differences.
    upto: the market time the data reached when it ended early (a candle ending after it was still open: never stored,
    so not compared); None for a full session."""
    open_ = open_ or _dt.datetime.combine(day, _dt.time(9, 15), cal.ist())
    close = close or _dt.datetime.combine(day, _dt.time(15, 30), cal.ist())
    mins = {"1m": 1, "5m": 5, "15m": 15}
    trades = []
    for f in sorted((Path(home) / "normalized" / day.isoformat()).glob("*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            x = json.loads(line)
            if x.get("status") == "accepted" and x.get("trade") and x.get("kind") == "quote":
                trades.append(x)
    built = {}
    preopen = {}
    for x in trades:
        t = _dt.datetime.fromisoformat(x["exchange_time"])
        if t < open_:
            preopen[x["instrument"]] = x.get("volume")
            continue
        if t >= close:
            continue
        for tf, m in (("1m", 1), ("5m", 5), ("15m", 15)):
            if tf in (x.get("late") or []):                  # too late for this timeframe's candle: never applied
                continue
            k = int((t - open_).total_seconds() // (60 * m))
            start = open_ + _dt.timedelta(minutes=m * k)
            key = "C|%s|%s|%s" % (tf, x["instrument"], start.isoformat())
            c = built.setdefault(key, {"open": x["ltp"], "high": x["ltp"], "low": x["ltp"], "close": x["ltp"], "trades": 0,
                                       "cum": None, "instrument": x["instrument"], "tf": tf, "start": start})
            c["high"], c["low"], c["close"] = max(c["high"], x["ltp"]), min(c["low"], x["ltp"]), x["ltp"]
            c["trades"] += 1
            if x.get("volume") is not None:
                c["cum"] = x["volume"] if c["cum"] is None else max(c["cum"], x["volume"])
    # volume: the cumulative at the candle's last trade minus the previous candle's (or the pre-open baseline)
    if upto is not None:
        built = {k: c for k, c in built.items() if c["start"] + _dt.timedelta(minutes=mins[c["tf"]]) <= upto}
    by = {}
    for key, c in built.items():
        by.setdefault((c["instrument"], c["tf"]), []).append(c)
    for (iid, tf), cs in by.items():
        prev = preopen.get(iid, 0)
        for c in sorted(cs, key=lambda c: c["start"]):
            c["volume"] = None if c["cum"] is None or prev is None else c["cum"] - prev
            prev = c["cum"] if c["cum"] is not None else prev
    stored = {}
    p = Path(home) / "candles" / ("%s.jsonl" % day.isoformat())
    for line in p.read_text(encoding="utf-8").splitlines():
        x = json.loads(line)
        stored[x["key"]] = x
    diffs = []
    tradable = {k: v for k, v in stored.items() if v["instrument"] in {c["instrument"] for c in built.values()}}
    for key in sorted(set(built) | set(tradable)):
        a, b = built.get(key), tradable.get(key)
        if a is None or b is None:
            diffs.append({"key": key, "oracle": a is not None, "stored": b is not None})
            continue
        for fld in ("open", "high", "low", "close", "trades", "volume"):
            if a[fld] != b[fld]:
                diffs.append({"key": key, "field": fld, "oracle": a[fld], "stored": b[fld]})
    return {"candles_compared": len(set(built) & set(tradable)), "differences": diffs}


# ---------------------------------------------------------------- performance

def _rss():
    try:
        import psutil
        return psutil.Process().memory_info().rss
    except Exception:
        return None


def _peak():
    try:
        import psutil
        mi = psutil.Process().memory_info()
        return getattr(mi, "peak_wset", None) or mi.rss
    except Exception:
        return None


def performance(out=None, instruments=50, runtime_minutes=10):
    """A full synthetic session: journal size, recorder-report time and memory, and the runtime's throughput."""
    from ..broker.kotak import report as R
    previous = logging.root.manager.disable
    logging.disable(logging.CRITICAL)
    try:
        out = Path(out or tempfile.mkdtemp(prefix="intraday_perf_"))
        t0 = time.time()
        path, frames, packets = FX.write_full_session(out / "feed", instruments)
        gen = time.time() - t0
        size = path.stat().st_size
        # peak process memory from the operating system (tracemalloc makes a full session impractically slow)
        before = _rss()
        t0 = time.time()
        rep = R.report(out / "feed", FX.DAY, now=FX.at(16, 0))
        rtime = time.time() - t0
        peak = _peak() - before if _peak() is not None and before is not None else None
        # the runtime on the first `runtime_minutes` of the continuous session
        cut = FX.at(9, 15 + runtime_minutes)
        sl = out / "slice"
        w = J.JournalWriter(sl, day=FX.DAY, clock_ns=lambda: int(FX.at(9, 0).timestamp() * 1e9))
        n = 0
        for e in J.scan(path, []):
            if e["t"] > cut.timestamp() * 1e9:
                break
            w.write(e["k"], e["t"], e["d"])
            n += 1
        w.close()
        shutil.copy(path.with_suffix(".meta.json"), w.path.with_suffix(".meta.json"))
        rt = _rt(out / "home", sl)
        rt.start(FX.at(9, 0))
        t0 = time.time()
        rt.replay([w.path])
        rtt = time.time() - t0
        tel = rt.telemetry()
        quotes = tel["events"]["quote"]
        rt.close()
        session_s = (FX.at(15, 40) - FX.at(9, 0)).total_seconds()
        slice_s = (cut - FX.at(9, 0)).total_seconds()
        return {"instruments": instruments, "frames": frames, "packets": packets, "journal_mb": round(size / 1e6, 1),
                "generate_s": round(gen, 1),
                "report": {"seconds": round(rtime, 1), "peak_above_baseline_mb": round(peak / 1e6, 1) if peak else None,
                           "peak_to_file": round(peak / size, 3) if peak else None,
                           "ticks": rep["totals"]["ticks"], "complete": rep["coverage"]["complete"],
                           "why_not": rep["coverage"]["why_not_complete"][:3]},
                "runtime_slice": {"market_seconds": slice_s, "entries": n, "wall_seconds": round(rtt, 1),
                                  "quote_events": quotes, "candle_events": tel["events"]["candle"],
                                  "entries_per_second": round(n / rtt, 1),
                                  "keeps_up": rtt < slice_s,
                                  "real_time_factor": round(slice_s / rtt, 2),
                                  "full_session_estimate_s": round(rtt * session_s / slice_s)}}
    finally:
        logging.disable(previous)
