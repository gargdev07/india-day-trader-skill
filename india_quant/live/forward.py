"""The forward tracker: strategies run on data nobody had seen when they were designed (from protocol periods.forward_paper_from).

It uses the research engine and the gate's integrity checks unchanged, so a forward trade is computed exactly as a backtest
trade would be. It is evidence only: it never moves a status, and a rejected strategy tracked here stays rejected.
"""

import datetime as _dt

from ..research import cost_check as K
from ..research import fill_check as FC
from ..research import runner as R
from ..research import stats as S
from ..strategy import registry, sim
from ..strategy.library import first_sessions_of_month


def _summary(trades):
    rs = [t["r_net"] for t in trades]
    if not rs:
        return {"trades": 0}
    wins = [r for r in rs if r > 0]
    loss = -sum(r for r in rs if r < 0)
    return {"trades": len(rs), "avg_r_net": round(S.mean(rs), 4), "sum_r_net": round(sum(rs), 3),
            "win_rate": round(len(wins) / len(rs), 3), "profit_factor": round(sum(wins) / loss, 3) if loss > 0 else None,
            "net_inr": round(sum(t["net"] for t in trades), 2)}


def next_session_signals(s, ds, protocol):
    """Signals on the latest session, for the next open. -> [{symbol, signal_date, close, stop_distance, reason}]."""
    kind = s.definition.kind
    lo, hi, _ = R.D.periods(protocol)["forward"]
    last = ds.calendar[-1] if ds.calendar else max(bl[-1]["d"] for bl in ds.bars.values())
    out = []
    if kind == "cross_sectional":
        g = R.Gated(s, lo, hi)
        if last not in set(g.rebalance_dates(ds.calendar)):
            return out
        snap = {}
        for sym, bars in ds.bars.items():
            if bars and bars[-1]["d"] == last:
                snap[sym] = (len(bars) - 1, bars, s.prepare(bars, ds.context))
        for sig in g.select(last, snap, ds.context):
            i, bars, f = snap[sig.instrument]
            out.append({"symbol": sig.instrument, "signal_date": str(last), "close": bars[i]["c"],
                        "stop_distance": s.exit_plan(i, bars, f, ds.context).stop_distance, "reason": sig.reason})
        return out
    gate = R.FutGated(s, lo, hi) if kind == "futures" else R.Gated(s, lo, hi)
    for sym, bars in ds.bars.items():
        if not bars or bars[-1]["d"] != last:
            continue
        f = s.prepare(bars, ds.context)
        i = len(bars) - 1
        sig = gate.signal_at(i, bars, f, ds.context)
        if sig is None:
            continue
        args = (i, bars, f, ds.context) + ((1 if sig.direction == "long" else -1,) if kind == "futures" else ())
        out.append({"symbol": sym, "signal_date": str(last), "close": bars[i]["c"], "direction": sig.direction,
                    "stop_distance": s.exit_plan(*args).stop_distance, "reason": sig.reason})
    return out


def open_positions(s, ds, protocol):
    """Positions a forward signal opened that have not finished yet: [{symbol, signal_date, entry_date, entry, stop, last_close}]."""
    kind = s.definition.kind
    lo, hi, _ = R.D.periods(protocol)["forward"]
    slip = R.section(kind, protocol)[3]
    out = []
    if kind == "cross_sectional":
        rebal = [d for d in first_sessions_of_month(ds.calendar) if d >= lo]
        if not rebal:
            return out
        d = rebal[-1]
        snap = {}
        for sym, bars in ds.bars.items():
            k = next((j for j in range(len(bars) - 1, -1, -1) if bars[j]["d"] == d), None)
            if k is not None:
                snap[sym] = (k, bars[:k + 1], s.prepare(bars[:k + 1], ds.context))
        for sig in R.Gated(s, lo, hi).select(d, snap, ds.context):
            k, _, f = snap[sig.instrument]
            bars = ds.bars[sig.instrument]
            plan = s.exit_plan(k, bars[:k + 1], f, ds.context)
            t = sim.run_daily(bars, k, plan, slip)
            if k + 1 < len(bars) and (t is None or t["exit_why"] in ("time", "data ended")):
                out.append({"symbol": sig.instrument, "signal_date": str(d), "entry_date": str(bars[k + 1]["d"]),
                            "entry": round(bars[k + 1]["o"] * (1 + slip / 1e4), 2), "last_close": bars[-1]["c"]})
        return out
    if kind != "per_stock":
        return out
    g = R.Gated(s, lo, hi)
    for sym, bars in ds.bars.items():
        f = s.prepare(bars, ds.context)
        start = next((j for j, b in enumerate(bars) if b["d"] >= lo), len(bars))
        busy = -1
        for i in range(start, len(bars) - 1):
            if i <= busy or g.signal_at(i, bars, f, ds.context) is None:
                continue
            plan = s.exit_plan(i, bars, f, ds.context)
            t = sim.run_daily(bars, i, plan, slip)
            if t is not None:
                busy = t["exit_index"]
            elif sim.opens(bars, i, plan, slip):
                out.append({"symbol": sym, "signal_date": str(bars[i]["d"]), "entry_date": str(bars[i + 1]["d"]),
                            "entry": round(bars[i + 1]["o"] * (1 + slip / 1e4), 2), "last_close": bars[-1]["c"]})
                break
    return out


def track(root, ids, protocol=None):
    """-> {strategy key: {status, kind, summary, integrity, last_session, next_session_signals, trades}}."""
    protocol = protocol or R.load_protocol()[0]
    out = {}
    for sid in ids:
        s = registry.get(*sid.split("@", 1)) if "@" in sid else registry.get(sid)   # id or id@version
        kind = s.definition.kind
        if kind == "intraday":
            out[s.definition.key()] = {"status": registry.status(sid), "kind": kind, "skipped": "not tracked: %s" % kind}
            continue
        try:
            out[s.definition.key()] = _track_one(s, kind, root, protocol)
        except Exception as e:                 # one dataset failing never hides the others; the run reports it
            out[s.definition.key()] = {"status": registry.status(sid), "kind": kind, "error": "%s: %s" % (type(e).__name__, e)}
    return out


def _track_one(s, kind, root, protocol):
    ds = R.dataset(kind, root, protocol, "forward")
    trades = R.run(s, ds, protocol)
    slip = R.section(kind, protocol)[3]
    if kind == "options":                      # the fill audit and cost reconciliation cover cash and futures only
        integrity = {"fills": "not audited (options: fills are india_quant.options.sim's, at the day's option prices)",
                     "costs": "not reconciled (options)"}
    else:
        integrity = {"fills": FC.audit(trades, ds, kind, slip)["by_problem"], "costs": K.reconcile(trades, ds, kind)["by_problem"]}
    return {
        "status": registry.status(s.definition.id), "kind": kind, "summary": _summary(trades), "integrity": integrity,
        "last_session": str(ds.calendar[-1]) if ds.calendar else None,
        "next_session_signals": next_session_signals(s, ds, protocol) if kind != "options" else [],
        "open_positions": open_positions(s, ds, protocol) if kind not in ("futures", "options") else [],
        "trades": [{k: (str(v) if isinstance(v, _dt.date) else v) for k, v in t.items()
                    if k in ("symbol", "signal_date", "entry_date", "exit_date", "entry", "exit", "exit_why", "shares", "costs", "r_net", "net")}
                   for t in trades]}
