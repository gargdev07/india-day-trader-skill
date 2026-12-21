"""Backtest-to-live parity (fix plan B20): after a session, the intraday simulator (research.trade_path, the one
execution model) replays the day's live-built 5-minute candles for every strategy in a book, and each simulated trade is
matched with what the paper book did.

    python -m india_quant.ops parity [--date D]

Per strategy and stock it reports:
  * signals in one and not the other (the same candle, by its start time);
  * live orders the book refused, with the reasons;
  * entry and exit price differences in bps (live fill against the model's price);
  * slippage against the model: the live entry against the next bar's open, compared with the model's slip_bps;
  * entries the model misses at the broker's protection band (fix plan B6);
  * latency from the signal candle's close to the order and to the fill.
Rolling statistics over the last 20 reported sessions, and a flag on any strategy whose live entry slippage exceeds the
model's assumption. Read only: the ledgers and candle files are opened, never written.
"""

import datetime as _dt
import json
import sqlite3
from pathlib import Path

ROLLING = 20
SLOTS = 75


def _ist(ts):
    return _dt.datetime.fromisoformat(str(ts))


def day_bars(book_home, day):
    """{symbol: [bar or None] * 75} from the book's live-built 5-minute candles (<home>/candles/<day>.jsonl)."""
    p = Path(book_home) / "candles" / ("%s.jsonl" % day.isoformat())
    out = {}
    if not p.exists():
        return out
    for line in p.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        c = json.loads(line)
        if c.get("timeframe") != "5m":
            continue
        start = _ist(c["start"])
        k = (start.hour * 60 + start.minute - (9 * 60 + 15)) // 5
        if not 0 <= k < SLOTS:
            continue
        out.setdefault(c["instrument"], [None] * SLOTS)[k] = {
            "start": start, "o": c["open"], "h": c["high"], "l": c["low"], "c": c["close"], "v": c.get("volume"),
            "quality": c.get("quality") or []}
    # an index has no volume and is never traded: only stocks are replayed
    return {s: b for s, b in out.items() if any(x and x.get("v") for x in b)}


def ledger(book_home, day):
    """What the book did on `day`: signals, orders, fills and refusals, read only from <home>/ledger.sqlite."""
    p = Path(book_home) / "ledger.sqlite"
    doc = {"signals": [], "orders": {}, "fills": [], "rejected": {}}
    if not p.exists():
        return doc
    con = sqlite3.connect(p.resolve().as_uri() + "?mode=ro", uri=True, timeout=10)
    try:
        rows = con.execute("select at, kind, payload from events where at like ? and kind in "
                           "('engine_signal', 'engine_order_created', 'fill', 'order_rejected') order by seq",
                           ("%s%%" % day.isoformat(),)).fetchall()
    except sqlite3.Error:
        return doc
    finally:
        con.close()
    for at, kind, payload in rows:
        x = json.loads(payload)
        if kind == "engine_signal" and x.get("role") == "entry":
            candle = x.get("event_id", "").split("|")
            doc["signals"].append({"strategy": x["strategy"], "symbol": x["instrument_id"], "at": at,
                                   "candle": candle[-1] if len(candle) == 4 else None, "price": x.get("price"),
                                   "stop": x.get("stop_loss"), "order_id": "ORD-" + x["signal_id"]})
        elif kind == "engine_order_created":
            doc["orders"][x["order_id"]] = dict(x, at=at)
        elif kind == "fill":
            doc["fills"].append(dict(x, at=at))
        elif kind == "order_rejected":
            doc["rejected"][x.get("client_order_id")] = x.get("reasons")
    return doc


def simulate(strategies, bars, prev_close=None):
    """{(strategy, symbol): trade_path result} for every strategy that signals on the day's bars."""
    from ..intraday import research as RS
    out = {}
    for sid in strategies:
        try:
            rule, params = RS.strategy_params(sid)
        except Exception as e:                     # a strategy the simulator cannot run is reported, not skipped
            out[(sid, "*")] = {"error": "%s: %s" % (type(e).__name__, e)}
            continue
        for sym, b in sorted(bars.items()):
            p = dict(params)
            if prev_close and sym in prev_close:
                p["prev_close_by_date"] = {b0["start"].date(): prev_close[sym] for b0 in b if b0}
            t = RS.trade_path(rule, p, b)
            if t is not None:
                out[(sid, sym)] = t
    return out


def _bps(a, b):
    return round((a / b - 1) * 10000, 2) if a and b else None


def compare(sim, book, bars, slip_bps=3.0):
    """One row per (strategy, stock) that signalled in either. -> [row]"""
    live = {}
    for s in book["signals"]:
        live.setdefault((s["strategy"], s["symbol"]), s)                 # the first entry signal of the day
    fills_by = {}
    for f in book["fills"]:
        fills_by.setdefault(f.get("client_order_id"), []).append(f)
    rows = []
    for key in sorted(set(sim) | set(live)):
        sid, sym = key
        t, s = sim.get(key), live.get(key)
        row = {"strategy": sid, "symbol": sym}
        if t and "error" in t:
            row.update(status="simulator error", detail=t["error"])
            rows.append(row)
            continue
        sim_at = t.get("signal_at").isoformat() if t and t.get("signal_at") else None
        row["sim_signal"] = sim_at
        row["live_signal"] = s["candle"] if s else None
        if t and s:
            row["status"] = "both" if sim_at == s["candle"] else "both, different candle"
        else:
            row["status"] = "simulated only" if t else "live only"
        if t and t.get("missed"):
            row["missed_at_band"] = True
        if t and "skipped" in t:
            row["sim_skipped"] = t["skipped"]
        if s:
            oid = s["order_id"]
            o = book["orders"].get(oid)
            if oid in book["rejected"]:
                row["live_refused"] = book["rejected"][oid]
            if o:
                end = _ist(s["candle"]) + _dt.timedelta(minutes=5) if s["candle"] else None
                row["latency_order_s"] = round((_ist(o["at"]) - end).total_seconds(), 1) if end else None
            fs = fills_by.get(oid) or []
            if fs:
                f = fs[0]
                row["live_entry"] = f.get("price")
                end = _ist(s["candle"]) + _dt.timedelta(minutes=5) if s["candle"] else None
                row["latency_fill_s"] = round((_ist(f["at"]) - end).total_seconds(), 1) if end else None
                if t and "entry" in t:
                    row["entry_diff_bps"] = _bps(f.get("price"), t["entry"])
                    nxt = bars.get(sym, [None] * SLOTS)[t["entry_index"]] if t.get("entry_index") is not None else None
                    if nxt:
                        row["live_slippage_bps"] = _bps(f.get("price"), nxt["o"])
                        row["model_slippage_bps"] = slip_bps
        if t and "entry" in t:
            row["sim_entry"] = round(t["entry"], 2)
            row["sim_exit"] = round(t["exit"], 2)
            row["sim_exit_reason"] = t["exit_reason"]
        rows.append(row)
    return rows


def book_strategies(book):
    """The strategies a book runs, from configuration: "main" the enabled intraday strategies (not test-only),
    "shadow" config/intraday/intraday.json's shadow list."""
    from ..intraday import shadow_book as SB
    from ..intraday.runtime import load_intraday_config
    if book == "shadow":
        return list(SB.shadow_strategies())
    return [s["id"] for s in load_intraday_config()["strategies"] if s.get("enabled", True) and not s.get("test_only")]


def session(day, books, data_root=None):
    """The parity document for one session. books = {"main": home, "shadow": home}."""
    from ..intraday import shadow_book as SB
    prev = SB.previous_closes(day, data_root) if data_root else SB.previous_closes(day)
    doc = {"session": day.isoformat(), "books": {}}
    for name, home in books.items():
        bars = day_bars(home, day)
        book = ledger(home, day)
        # the configured strategies, plus any that signalled that day (a session before a retirement is still compared)
        strategies = book_strategies(name)
        strategies += sorted({x["strategy"] for x in book["signals"]} - set(strategies))
        rows = compare(simulate(strategies, bars, prev), book, bars)
        both = [r for r in rows if r["status"].startswith("both")]
        slips = [r["live_slippage_bps"] for r in rows if r.get("live_slippage_bps") is not None]
        doc["books"][name] = {
            "strategies": strategies, "stocks_with_bars": len(bars), "rows": rows,
            "totals": {"signals_simulated": sum(1 for r in rows if r.get("sim_signal")),
                       "signals_live": sum(1 for r in rows if r.get("live_signal")),
                       "matched": len(both), "same_candle": sum(1 for r in both if r["status"] == "both"),
                       "simulated_only": sum(1 for r in rows if r["status"] == "simulated only"),
                       "live_only": sum(1 for r in rows if r["status"] == "live only"),
                       "live_refused": sum(1 for r in rows if r.get("live_refused")),
                       "live_fills": sum(1 for r in rows if r.get("live_entry") is not None),
                       "missed_at_band": sum(1 for r in rows if r.get("missed_at_band")),
                       "mean_live_slippage_bps": round(sum(slips) / len(slips), 2) if slips else None},
            "refusal_reasons": _reasons(rows)}
    return doc


def _reasons(rows):
    out = {}
    for r in rows:
        for why in r.get("live_refused") or []:
            out[why] = out.get(why, 0) + 1
    return out


# ---------------------------------------------------------------- storage, rolling statistics, the report text

def save(ops_home, doc):
    from ..data.atomic import publish_text
    p = Path(ops_home) / "parity" / ("%s.json" % doc["session"])
    p.parent.mkdir(parents=True, exist_ok=True)
    publish_text(p, json.dumps(doc, indent=1, default=str) + "\n")
    return p


def rolling(ops_home, upto, n=ROLLING, model_slip_bps=3.0):
    """Statistics over the last n stored sessions up to `upto`, per book and strategy; a strategy whose mean live entry
    slippage exceeds the model's is flagged."""
    files = sorted(p for p in (Path(ops_home) / "parity").glob("*.json") if p.stem <= upto.isoformat())[-n:]
    agg = {}
    for p in files:
        d = json.loads(p.read_text(encoding="utf-8"))
        for book, b in d["books"].items():
            for r in b["rows"]:
                a = agg.setdefault((book, r["strategy"]), {"sessions": set(), "sim": 0, "live": 0, "matched": 0,
                                                            "refused": 0, "fills": 0, "slips": []})
                a["sessions"].add(d["session"])
                a["sim"] += bool(r.get("sim_signal"))
                a["live"] += bool(r.get("live_signal"))
                a["matched"] += r["status"].startswith("both")
                a["refused"] += bool(r.get("live_refused"))
                a["fills"] += r.get("live_entry") is not None
                if r.get("live_slippage_bps") is not None:
                    a["slips"].append(r["live_slippage_bps"])
    out = {}
    for (book, sid), a in sorted(agg.items()):
        slip = round(sum(a["slips"]) / len(a["slips"]), 2) if a["slips"] else None
        out["%s/%s" % (book, sid)] = {
            "sessions": len(a["sessions"]), "signals_simulated": a["sim"], "signals_live": a["live"],
            "matched": a["matched"], "match_rate": round(a["matched"] / max(a["sim"], a["live"], 1), 3),
            "live_refused": a["refused"], "live_fills": a["fills"], "mean_live_slippage_bps": slip,
            "slippage_flag": slip is not None and slip > model_slip_bps}
    return {"sessions": [p.stem for p in files], "by_strategy": out}


def text(doc, roll):
    L = ["## Parity: backtest against the paper books (fix plan B20)", ""]
    for name, b in doc["books"].items():
        t = b["totals"]
        L.append("**%s book** (%s; %d stocks with live 5-minute candles): simulated %d signals, live %d; matched %d "
                 "(same candle %d); simulated only %d, live only %d; live orders refused %d; live fills %d; missed at the "
                 "protection band %d; mean live entry slippage %s bps (model 3)." % (
                     name, ", ".join(b["strategies"]), b["stocks_with_bars"], t["signals_simulated"], t["signals_live"],
                     t["matched"], t["same_candle"], t["simulated_only"], t["live_only"], t["live_refused"],
                     t["live_fills"], t["missed_at_band"], t["mean_live_slippage_bps"]))
        if b["refusal_reasons"]:
            L.append("Refused because: " + "; ".join("%s (%d)" % kv for kv in sorted(b["refusal_reasons"].items(),
                                                                                     key=lambda kv: -kv[1])))
        L.append("")
    if roll["by_strategy"]:
        L += ["Rolling, last %d sessions:" % len(roll["sessions"]), "",
              "| book/strategy | sessions | simulated | live | matched | match rate | refused | fills | live slippage bps | flag |",
              "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for k, v in roll["by_strategy"].items():
            L.append("| %s | %d | %d | %d | %d | %s | %d | %d | %s | %s |" % (
                k, v["sessions"], v["signals_simulated"], v["signals_live"], v["matched"], v["match_rate"],
                v["live_refused"], v["live_fills"], v["mean_live_slippage_bps"],
                "**SLIPPAGE ABOVE THE MODEL**" if v["slippage_flag"] else ""))
        L.append("")
    return L
