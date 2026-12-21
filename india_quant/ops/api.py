"""Read-only data for the terminal's pages, each built at request time from persisted records only.

    markets(day)          instruments of the session: price, change against NSE's previous close, candle counts, quality
    candles(day, s, tf)   one instrument's completed candles (the candle store the engine wrote)
    paper(day)            the paper lifecycle of both intraday books: orders, state changes, fills (slippage, costs),
                          protective exits, closed positions; and the daily shadow book's hypothetical trades
    strategy(key, day)    one strategy version: definition, research verdict, status history, per-session evaluation
                          history, trades and cumulative hypothetical performance
    history()             every session that left a record, and the daily shadow book's per-strategy daily net P&L
    research()            the research results of every version, the intraday Kotak backtest, pre-registrations
    settings()            the limits and homes in force (read only)

A value that no record holds is None, and the page says "not available": nothing is estimated or filled in.
"""

import csv
import datetime as _dt
import json
from pathlib import Path

from . import REPO, homes
from . import registry as R
from .supervisor import _json

INDEX_NAMES = {"NIFTY 50": "NIFTY 50", "NIFTY BANK": "NIFTY BANK"}


# ---------------------------------------------------------------- markets

def _candle_rows(h, day):
    p = h["intraday"] / "candles" / ("%s.jsonl" % day)
    if not p.exists():
        p = h["intraday_shadow"] / "candles" / ("%s.jsonl" % day)
    if not p.exists():
        return []
    out = []
    with open(p, encoding="utf-8") as fh:
        for ln in fh:
            try:
                out.append(json.loads(ln))
            except ValueError:
                continue
    return out


def _previous_closes(h, day):
    """{symbol: NSE close of the last session before `day`} for stocks and the two indices; {} when qdata is absent."""
    out = {}
    try:
        import pyarrow.parquet as pq
        p = h["data"] / "processed" / "cash_eq_adjusted.parquet"
        if p.exists():
            t = pq.read_table(p, columns=["date", "symbol", "close_raw"],
                              filters=[("date", "<", day), ("date", ">=", day - _dt.timedelta(days=12))]).to_pydict()
            if t["date"]:
                last = max(t["date"])
                out.update({s: c for d, s, c in zip(t["date"], t["symbol"], t["close_raw"]) if d == last and c})
                out["__date__"] = str(last)
                out["__cash_date__"] = str(last)
        p = h["data"] / "processed" / "index_eod.parquet"
        if p.exists():
            t = pq.read_table(p, columns=["date", "index", "close"]).to_pylist()
            rows = [r for r in t if r["date"] < day]
            if rows:
                last = max(r["date"] for r in rows)
                out.update({r["index"]: r["close"] for r in rows if r["date"] == last})
                out["__index_date__"] = str(last)
    except Exception:
        pass
    return out


def markets(day, h=None):
    h = h or homes()
    rows = _candle_rows(h, day)
    prev = _previous_closes(h, day)
    tel = _json(h["intraday"] / "telemetry.json") or _json(h["intraday_shadow"] / "telemetry.json") or {}
    same = str(tel.get("at", ""))[:10] == str(day)
    subs = (((tel.get("subscriptions") or {}).get("instruments")) or {}) if same else {}
    def _name(x):                                    # the feed's index subscriptions are "<NAME>-IN": one row per index
        return x[:-3] if isinstance(x, str) and x.endswith("-IN") else x
    by_sym = {_name(v.get("symbol")): dict(v, key=k) for k, v in subs.items()}
    per = ((tel.get("ticks") or {}).get("per_instrument") or {}) if same else {}
    inst = {}
    for c in rows:
        x = inst.setdefault(c["instrument"], {"counts": {}, "quality": {}, "first": None, "last": None, "high": None, "low": None})
        x["counts"][c["timeframe"]] = x["counts"].get(c["timeframe"], 0) + 1
        if c["timeframe"] == "5m":
            for q in c.get("quality") or []:
                x["quality"][q] = x["quality"].get(q, 0) + 1
            if x["first"] is None:
                x["first"] = c
            x["last"] = c
            x["high"] = c["high"] if x["high"] is None else max(x["high"], c["high"])
            x["low"] = c["low"] if x["low"] is None else min(x["low"], c["low"])
    from .supervisor import DEFAULT_SYMBOLS
    watched = set(DEFAULT_SYMBOLS.split(",")) | set(INDEX_NAMES)
    fallback = watched & set(prev)
    out = []
    for sym in sorted((set(inst) | set(by_sym) | fallback) - {None}):
        x = inst.get(sym) or {"counts": {}, "quality": {}, "first": None, "last": None, "high": None, "low": None}
        s, t = by_sym.get(sym) or {}, per.get(sym) or {}
        last_px = t.get("ltp") if t.get("ltp") is not None else (x["last"] or {}).get("close")
        pc = prev.get(sym)
        price_source = "recorded_tick" if t.get("ltp") is not None else "recorded_candle" if last_px is not None else None
        close_date = prev.get("__index_date__" if sym in INDEX_NAMES else "__cash_date__") or prev.get("__date__")
        if last_px is None and pc is not None:
            last_px, price_source = pc, "previous_close"
        observed = price_source != "previous_close"
        price_date = str(day) if observed and price_source else close_date
        out.append({"symbol": sym, "is_index": sym in INDEX_NAMES, "class": s.get("class"), "last": last_px,
                    "price_source": price_source, "price_date": price_date, "prev_close": pc, "change": round(last_px - pc, 2) if observed and last_px is not None and pc else None,
                    "change_pct": round(100 * (last_px / pc - 1), 2) if observed and last_px is not None and pc else None,
                    "day_open": (x["first"] or {}).get("open"), "day_high": x["high"], "day_low": x["low"],
                    "first_candle": ((x["first"] or {}).get("start") or "")[11:16] or None,
                    "last_candle": ((x["last"] or {}).get("start") or "")[11:16] or None,
                    "candles_5m": x["counts"].get("5m", 0), "candles_1m": x["counts"].get("1m", 0),
                    "candles_15m": x["counts"].get("15m", 0), "quality_flags": x["quality"],
                    # an index's ticks are counted by the validator, not by the subscription tracker: its state comes from them
                    "status": "previous_close" if not observed else (("live" if t.get("fresh") else "silent") if sym in INDEX_NAMES and t.get("accepted") else s.get("status")),
                    "tick_age_seconds": s.get("tick_age_seconds"), "last_tick": s.get("last_tick") or t.get("recv"),
                    "last_exchange_time": s.get("last_exchange_time"), "acknowledged": s.get("acknowledged"),
                    "accepted": t.get("accepted") if sym in INDEX_NAMES and t.get("accepted") else s.get("accepted"),
                    "rejected": t.get("rejected") if sym in INDEX_NAMES and t.get("accepted") else s.get("rejected"), "stale": t.get("stale"),
                    "lag_seconds": t.get("lag_seconds"), "last_rejection": s.get("last_rejection")})
    feed = (tel.get("feed") or {}) if same else {}
    expected_5m = 75
    return {"day": str(day), "available": bool(rows or subs), "has_prices": any(x["last"] is not None for x in out), "market_observed": any(x["price_source"] in ("recorded_tick", "recorded_candle") for x in out), "previous_close_date": prev.get("__date__"),
            "instruments": out, "expected_5m_candles_full_session": expected_5m,
            "feed": {"state": feed.get("state"), "connections": feed.get("connections"), "disconnects": feed.get("disconnects"),
                     "last_frame": feed.get("last_frame"), "frames": feed.get("frames"), "outages": feed.get("outages") or []},
            "candles_built": ((tel.get("candles") or {}).get("built")) if same else None,
            "late_candles": ((tel.get("candles") or {}).get("late")) if same else None,
            "telemetry_at": tel.get("at") if same else None,
            "note": None if (rows or subs) else "no market record for %s: the live feed did not run on that date" % day}


def candles(day, symbol, tf="5m", h=None):
    h = h or homes()
    rows = [c for c in _candle_rows(h, day) if c["instrument"] == symbol and c["timeframe"] == tf]
    return {"day": str(day), "symbol": symbol, "timeframe": tf,
            "candles": [{"t": c["start"], "o": c["open"], "h": c["high"], "l": c["low"], "c": c["close"], "v": c.get("volume"),
                         "q": c.get("quality") or []} for c in rows]}


# ---------------------------------------------------------------- paper lifecycle

def _book_lifecycle(home, day, label):
    evs = R._events(Path(home) / "ledger.sqlite", str(day), exclude=R.NOISY)
    orders, fills, exits, closed, policies, signals = {}, [], [], [], {}, []
    for at, k, p in evs:
        if k == "engine_signal":
            signals.append({"at": at, "strategy": p.get("strategy"), "instrument": p.get("instrument_id"), "side": p.get("side"),
                            "price": p.get("price"), "stop": p.get("stop_loss"), "reason": p.get("reason"),
                            "signal_id": p.get("signal_id"), "data_quality": p.get("data_quality")})
        elif k == "engine_order_created":
            orders[p["order_id"]] = {"order_id": p["order_id"], "at": at, "strategy": p.get("strategy"),
                                     "instrument": p.get("instrument_id"), "side": p.get("side"), "qty": p.get("qty"),
                                     "type": p.get("order_type"), "role": p.get("role"), "ref_price": p.get("ref_price"),
                                     "stop": p.get("stop_loss"), "signal_id": p.get("signal_id"), "state": "CREATED",
                                     "lifecycle": [{"at": at, "state": "CREATED", "reason": ""}], "fills": [], "test": p.get("test")}
        elif k == "engine_order_state" and p.get("order_id") in orders:
            o = orders[p["order_id"]]
            o["state"] = p.get("to")
            o["lifecycle"].append({"at": at, "state": p.get("to"), "reason": p.get("reason") or "; ".join(p.get("reasons") or [])})
        elif k == "fill":
            o = orders.get(p.get("client_order_id")) or {}
            ref = o.get("ref_price")
            slip = None
            if ref and p.get("price") is not None:
                slip = round((p["price"] - ref) * (1 if p.get("side") == "BUY" else -1), 4)
            f = {"at": at, "order_id": p.get("client_order_id"), "strategy": o.get("strategy"), "instrument": p.get("instrument"),
                 "side": p.get("side"), "qty": p.get("qty"), "price": p.get("price"), "ref_price": ref,
                 "slippage_per_share": slip, "slippage_bps": round(1e4 * slip / ref, 1) if slip is not None and ref else None,
                 "costs": p.get("costs"), "role": o.get("role"), "modelled_spread": p.get("modelled_spread")}
            fills.append(f)
            if o:
                o["fills"].append(f)
        elif k == "engine_exit_policy":
            policies[p["position_id"]] = {"position_id": p["position_id"], "opened_at": p.get("opened_at"),
                                          "instrument": p.get("instrument_id"), "entry_order": p.get("entry_order"),
                                          "strategy": (orders.get(p.get("entry_order")) or {}).get("strategy"),
                                          "qty": p.get("qty"), "avg": p.get("avg"), "initial_stop": p.get("initial_stop")}
        elif k == "engine_exit_order":
            exits.append({"at": at, "position_id": p.get("position_id"), "order_id": p.get("order_id"),
                          "condition": p.get("condition"), "type": p.get("order_type"), "trigger": p.get("trigger"),
                          "qty": p.get("qty"), "reason": p.get("reason"), "attempt": p.get("attempt")})
        elif k == "engine_exit_closed":
            pol = policies.get(p.get("position_id")) or {}
            closed.append({"at": at, "position_id": p.get("position_id"), "reason": p.get("reason"),
                           "instrument": pol.get("instrument"), "strategy": pol.get("strategy"), "qty": pol.get("qty"),
                           "entry": pol.get("avg"), "opened_at": pol.get("opened_at")})
    for c in closed:                                    # exit price and P&L from the position's own exit fills
        ex_orders = {e["order_id"] for e in exits if e["position_id"] == c["position_id"]}
        fs = [f for f in fills if f["order_id"] in ex_orders]
        q = sum(f["qty"] for f in fs)
        if q and c.get("entry") is not None:
            px = sum(f["price"] * f["qty"] for f in fs) / q
            entry_cost = sum(f["costs"] or 0 for f in fills if f["order_id"] == (policies.get(c["position_id"]) or {}).get("entry_order"))
            cost = entry_cost + sum(f["costs"] or 0 for f in fs)
            c.update(exit=round(px, 4), gross=round((px - c["entry"]) * q, 2), costs=round(cost, 2),
                     net=round((px - c["entry"]) * q - cost, 2))
    return {"label": label, "signals": signals, "orders": sorted(orders.values(), key=lambda o: o["at"]),
            "fills": fills, "exit_orders": exits, "closed": closed}


def paper(day, h=None):
    h = h or homes()
    led = h["daily"] / "shadow" / "shadow_ledger.sqlite"
    trades = []
    for at, k, d in R._events(led, None, ("shadow_entry", "shadow_exit")):
        if d.get("date") == str(day):
            trades.append({"at": at, "type": "entry" if k == "shadow_entry" else "exit", "strategy": d.get("strategy"),
                           "instrument": d.get("instrument"), "price": d.get("price"), "qty": d.get("qty"), "stop": d.get("stop"),
                           "target": d.get("target"), "entry": d.get("entry"), "net": d.get("net"), "gross": d.get("gross"),
                           "r_net": d.get("r_net"), "costs": d.get("costs"), "reason": d.get("reason"),
                           "signal_session": d.get("signal_session")})
    return {"day": str(day),
            "main": _book_lifecycle(h["intraday"], day, "ACTUAL PAPER (intraday main book; simulated fills by the paper broker)"),
            "shadow": _book_lifecycle(h["intraday_shadow"], day, "SHADOW (intraday; unapproved strategies; simulated)"),
            "daily_shadow_trades": trades}


def news_decisions(day, h=None):
    """Every risk decision the NEWS layer made on `day`, in both intraday books (what news did to trading)."""
    h = h or homes()
    out = []
    for name in ("intraday", "intraday_shadow"):
        for at, k, p in R._events(h[name] / "ledger.sqlite", str(day), ("engine_risk_decision",)):
            if p.get("layer") == "news":
                out.append({"at": at, "book": name, "strategy": p.get("strategy"), "approved": p.get("approved"),
                            "reasons": p.get("reasons"), "order_id": p.get("order_id")})
    return out


# ---------------------------------------------------------------- research

_RESEARCH_COLS = ("strategy", "version", "kind", "timeframe", "verdict", "protocol_status", "trades", "first_signal", "last_exit",
                  "win_rate", "expectancy_r", "profit_factor", "max_drawdown_r", "sharpe", "costs_inr", "net_inr",
                  "expectancy_r_costs_x2", "oos_walk_forward_r", "pbo", "bootstrap_lower_r", "news_B_trades",
                  "news_B_expectancy_r", "look_ahead", "data_quality", "limitations")


def _research_rows():
    p = REPO / "docs" / "completion" / "STRATEGY_BACKTEST_RESULTS.csv"
    if not p.exists():
        return []
    with open(p, encoding="utf-8", newline="") as fh:
        return [{k: (r.get(k) if r.get(k) != "" else None) for k in _RESEARCH_COLS} for r in csv.DictReader(fh)]


def research(h=None):
    h = h or homes()
    rows = _research_rows()
    intraday = _json(REPO / "docs" / "completion" / "intraday_kotak_backtest_2026-11-16.json") or {}
    exp = []
    p = REPO / "research" / "experiments.jsonl"
    kinds = {}
    if p.exists():
        for ln in p.read_text(encoding="utf-8").splitlines():
            try:
                e = json.loads(ln)
            except ValueError:
                continue
            kinds[e.get("kind")] = kinds.get(e.get("kind"), 0) + 1
            if e.get("kind") in ("preregistration", "exploratory", "confirmatory", "holdout"):
                exp.append({k: e.get(k) for k in ("id", "at", "kind", "strategy", "version", "verdict", "document", "note", "git_commit")})
    hist = h["history"] / "5min"
    stored = sorted(x.stem for x in hist.glob("*.parquet")) if hist.exists() else []
    need = h["history"] / "gap_and_go_symbols.txt"
    needed = need.read_text(encoding="utf-8").split() if need.exists() else []
    norm = {s.replace("&", "&").upper() for s in stored}
    have = [s for s in needed if s.upper() in norm]
    news = _json(REPO / "research" / "batch3" / "news_aware_results.json")
    return {"strategies": rows,
            "intraday_kotak_backtest": {k: {x: v.get(x) for x in ("trades", "win_rate", "avg_gross_r", "avg_net_r", "net_r_90pct_range",
                                                                  "costs_rupees", "symbols", "sessions", "verdict", "by_month_avg_net_r")}
                                        for k, v in intraday.items()},
            "intraday_note": "Kotak Neo 5-minute bars, 50 stocks, 2024-11-15..2026-11-13; exploratory, not approval evidence",
            "experiments": {"records": sum(kinds.values()), "by_kind": kinds, "key_records": exp[-12:]},
            "gap_and_go": {"preregistration": "research/PREREGISTRATION_GAP_AND_GO.md (E00335)",
                           "confirmatory_run": next((e for e in exp if e["kind"] == "confirmatory"), None),
                           "symbols_needed": len(needed), "symbols_stored": len(have),
                           "status": "data download in progress" if needed and len(have) < len(needed) - 12 else "data stored"},
            "news_aware": {"available": news is not None, "archive": (news or {}).get("archive") if isinstance(news, dict) else None},
            "verdict_meaning": {"REJECTED": "tested on history and failed a gate", "RESEARCH": "defined, not yet judged",
                                "RESEARCH_CANDIDATE": "passed development, awaiting validation or holdout",
                                "NOT_TESTABLE": "no suitable history when last reviewed", "APPROVED": "passed every gate"}}


# ---------------------------------------------------------------- one strategy

def strategy(key, day=None, h=None):
    h = h or homes()
    cat = {e["key"]: e for e in R.catalog()}
    e = cat.get(key)
    if e is None:
        return {"error": "unknown strategy %r" % key}
    res = next((r for r in _research_rows() if r["strategy"] == e["id"] and str(r["version"]) == str(e["version"])), None)
    status_hist = []
    st = _json(REPO / "research" / "strategy_status.json") or {}
    for x in st.get(e["id"], []) if isinstance(st, dict) else []:
        if str(x.get("version", "1")) == str(e["version"]) or e["version"] == "runtime":
            status_hist.append(x)
    history, trades, series = [], [], []
    lk = e["ledger_key"]
    if e["venue"] == "daily_shadow":
        rep_dir = h["daily"] / "shadow" / "reports"
        for p in sorted(rep_dir.glob("20*.json")) if rep_dir.exists() else []:
            d = _json(p) or {}
            s = (d.get("strategies") or {}).get(lk)
            history.append({"session": p.stem, "evaluated": s is not None, "instruments_evaluated": (s or {}).get("evaluated"),
                            "signals": (s or {}).get("signals"), "qualifying": (s or {}).get("qualifying"),
                            "rejected": (s or {}).get("rejected"), "note": (s or {}).get("note") or (s or {}).get("error") or
                            (None if s is not None else "version not loaded by the engine that ran this session")})
        cum = 0.0
        by_day = {}
        for at, k, d in R._events(h["daily"] / "shadow" / "shadow_ledger.sqlite", None, ("shadow_entry", "shadow_exit")):
            if d.get("strategy") != lk:
                continue
            trades.append({"date": d.get("date"), "type": "entry" if k == "shadow_entry" else "exit", "instrument": d.get("instrument"),
                           "price": d.get("price"), "qty": d.get("qty"), "stop": d.get("stop"), "target": d.get("target"),
                           "net": d.get("net"), "r_net": d.get("r_net"), "costs": d.get("costs"), "reason": d.get("reason")})
            if k == "shadow_exit":
                by_day[d.get("date")] = by_day.get(d.get("date"), 0.0) + (d.get("net") or 0)
        for dte in sorted(by_day):
            cum += by_day[dte]
            series.append({"date": dte, "net": round(by_day[dte], 2), "cumulative": round(cum, 2)})
    elif e["venue"] == R.MONTHLY_SHADOW:
        # Monthly CNC shadow is an isolated ledger, never the intraday book.
        from ..paper.ledger import Ledger
        path = h["data"] / "live" / "target_shadow" / key / "shadow.sqlite"
        if path.is_file():
            try:
                ledger = Ledger(path, read_only=True)
                try:
                    days = sorted({x["payload"].get("date") for x in ledger.events()
                                   if x["payload"].get("date")})
                finally:
                    ledger.close()
                for session in days:
                    try:
                        date = _dt.date.fromisoformat(session)
                    except (ValueError, TypeError):
                        continue
                    record = R._monthly_shadow(e, date, h)
                    history.append({"session": session, "evaluated": record["evaluated"],
                                    "cycles": record["evaluation_cycles"], "signals": record["signals"],
                                    "note": record["reason"]})
            except Exception:
                history = []
    elif e["venue"] == "forward_tracker":
        rep_dir = h["data"] / "live" / "reports"
        latest = None
        for p in sorted(rep_dir.glob("20??-??-??.json")) if rep_dir.exists() else []:
            d = _json(p) or {}
            f = (d.get("forward") or {}).get(key)
            history.append({"session": p.stem, "evaluated": bool(f and f.get("last_session") == p.stem and not f.get("error")),
                            "signals": len((f or {}).get("next_session_signals") or []) if f else None,
                            "note": (f or {}).get("error") or (f or {}).get("skipped") or
                            (None if f else "not in the forward tracker's list when this session ran")})
            if f and not f.get("error"):
                latest = f
        cum = 0.0
        for t in sorted((latest or {}).get("trades") or [], key=lambda t: str(t.get("exit_date"))):
            trades.append({"date": t.get("exit_date"), "type": "round trip", "instrument": t.get("symbol"), "price": t.get("exit"),
                           "entry": t.get("entry"), "entry_date": t.get("entry_date"), "qty": t.get("shares"), "net": t.get("net"),
                           "r_net": t.get("r_net"), "costs": t.get("costs"), "reason": t.get("exit_why")})
            cum += t.get("net") or 0
            series.append({"date": t.get("exit_date"), "net": t.get("net"), "cumulative": round(cum, 2)})
    else:
        aud = h["ops"] / "audit"
        for p in sorted(aud.glob("20*.json")) if aud.exists() else []:
            d = _json(p) or {}
            r = next((x for x in d.get("strategies", []) if x.get("key") == key), None)
            if r:
                history.append({"session": p.stem, "evaluated": r.get("evaluated"), "cycles": r.get("evaluation_cycles"),
                                "signals": r.get("signals"), "rejected": r.get("rejections"), "note": r.get("reason")})
        if day and e["kind"] == "intraday" and e["version"] == "runtime":
            lc = _book_lifecycle(h["intraday_shadow"], day, "")
            for c in lc["closed"]:
                if c.get("strategy") == e["id"]:
                    trades.append({"date": str(day), "type": "round trip", "instrument": c.get("instrument"), "entry": c.get("entry"),
                                   "price": c.get("exit"), "qty": c.get("qty"), "net": c.get("net"), "costs": c.get("costs"),
                                   "reason": c.get("reason")})
    exits = [t for t in trades if t.get("net") is not None]
    r_values = [t["r_net"] for t in exits if t.get("r_net") is not None]
    wins = [t for t in exits if t["net"] > 0]
    perf = {"closed_trades": len(exits), "win_rate": round(len(wins) / len(exits), 4) if exits else None,
            "net_inr": round(sum(t["net"] for t in exits), 2) if exits else None,
            "costs_inr": round(sum(t.get("costs") or 0 for t in exits), 2) if exits else None,
            "avg_r_net": round(sum(r_values) / len(r_values), 4) if r_values else None,
            "note": ("Monthly portfolio valuation and evidence are on Release readiness; individual trade metrics are not attributed here." if e["venue"] == R.MONTHLY_SHADOW else "hypothetical forward record; a short record is not evidence of an edge")}
    intr = (_json(REPO / "docs" / "completion" / "intraday_kotak_backtest_2026-11-16.json") or {}).get(e["id"]) \
        if e["venue"] == "intraday_shadow" else None
    from .release_view import strategy_evidence, strategy_diagnostics
    try:
        evidence = strategy_evidence(key)
    except Exception as exc:
        evidence = {"registered":e["version"]!="runtime","chain_ok":False,"runs":[],"stages":{},"error":type(exc).__name__}
    from .strategy_code import describe
    return {"entry": e, "implementation": describe(key), "experiment_evidence": evidence, "diagnostic": strategy_diagnostics(key), "research": res, "intraday_backtest": intr, "status_history": status_hist, "history": history,
            "trades": trades[-800:], "series": series, "performance": perf,
            "today": next((r for r in R.collect(day, h)["strategies"] if r["key"] == key), None) if day else None}


# ---------------------------------------------------------------- session history

def history(h=None):
    h = h or homes()
    days = {}

    def d(day):
        return days.setdefault(day, {"session": day, "daily_shadow": None, "forward_run": None, "intraday": None, "ops_report": False,
                                     "feed_recorded": False})
    by_strategy = {}
    for at, k, p in R._events(h["daily"] / "shadow" / "shadow_ledger.sqlite", None,
                              ("shadow_signal", "shadow_entry", "shadow_exit", "shadow_session_done")):
        day = p.get("session") if k == "shadow_signal" else p.get("date")
        if not day:
            continue
        x = d(day)
        s = x["daily_shadow"] or {"signals": 0, "entries": 0, "exits": 0, "net": 0.0, "done": False}
        if k == "shadow_signal":
            s["signals"] += 1
        elif k == "shadow_entry":
            s["entries"] += 1
        elif k == "shadow_exit":
            s["exits"] += 1
            s["net"] = round(s["net"] + (p.get("net") or 0), 2)
            by_strategy.setdefault(p.get("strategy"), {})[day] = round(
                by_strategy.get(p.get("strategy"), {}).get(day, 0.0) + (p.get("net") or 0), 2)
        else:
            s["done"] = True
        x["daily_shadow"] = s
    rep = h["data"] / "live" / "reports"
    for p in sorted(rep.glob("20??-??-??.json")) if rep.exists() else []:
        doc = _json(p) or {}
        d(p.stem)["forward_run"] = {"status": doc.get("status"), "errors": len(doc.get("errors") or []),
                                    "warnings": len(doc.get("warnings") or []), "tracked": len(doc.get("forward") or {})}
    for p in sorted((h["intraday"] / "reports").glob("session-*.json")) if (h["intraday"] / "reports").exists() else []:
        doc = _json(p) or {}
        d(p.stem.replace("session-", ""))["intraday"] = {"verdict": doc.get("verdict")}
    for p in sorted((h["ops"] / "reports").glob("session-*.json")) if (h["ops"] / "reports").exists() else []:
        day = p.stem.replace("session-", "")
        doc = _json(p) or {}
        x = d(day)
        x["ops_report"] = True
        x["totals"] = doc.get("totals")
    if h["feed"].exists():
        for p in h["feed"].iterdir():
            if p.is_dir() and len(p.name) == 10 and p.name[4] == "-" and list(p.glob("frames-*.jsonl")):
                d(p.name)["feed_recorded"] = True
    sessions = [days[k] for k in sorted(days, reverse=True)]
    cum, series = 0.0, []
    for day in sorted(days):
        s = days[day]["daily_shadow"]
        if s and s["exits"]:
            cum += s["net"]
            series.append({"date": day, "net": s["net"], "cumulative": round(cum, 2)})
    return {"sessions": sessions, "daily_shadow_series": series,
            "heatmap": {"dates": sorted({dd for v in by_strategy.values() for dd in v}),
                        "strategies": [{"strategy": s, "by_date": v, "total": round(sum(v.values()), 2)}
                                       for s, v in sorted(by_strategy.items())]},
            "note": "daily shadow book: hypothetical closed-trade net P&L by exit date"}


def settings(h=None):
    h = h or homes()
    from ..engine.engine import load_config
    cfg = load_config()
    try:
        from ..intraday.runtime import load_intraday_config
        icfg = load_intraday_config()
    except Exception:
        icfg = {}
    try:
        from ..news.service import load_config as news_config
        ncfg = news_config()
    except Exception:
        ncfg = {}
    from .supervisor import DEFAULT_SYMBOLS, FRESH
    return {"mode": "PAPER ONLY", "live_trading": "locked: no order endpoint exists in the code (the Kotak order adapter is a dry run)",
            "risk_limits": cfg.get("risk"), "paper_enabled": cfg.get("paper_enabled"), "approved_statuses": cfg.get("registry_statuses"),
            "intraday_capital": icfg.get("capital"), "shadow_capital_per_strategy": (cfg.get("shadow") or {}).get("capital"),
            "session_symbols": DEFAULT_SYMBOLS.split(","), "indices": ["Nifty 50", "Nifty Bank"],
            "freshness_thresholds_seconds": FRESH, "mandatory_news_sources": ncfg.get("mandatory_sources"),
            "homes": {k: str(v) for k, v in h.items()}, "timezone": "Asia/Kolkata (IST)",
            "launch": "powershell -ExecutionPolicy Bypass -File scripts\\start_trading_day.ps1"}
