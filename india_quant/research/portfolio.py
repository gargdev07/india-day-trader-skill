"""The portfolio simulator: a strategy's trades on ONE rupee account, with real limits (fix plan B1).

    python -m india_quant.research.portfolio rescore [--profile live|protocol] [--data-root ../qdata]
    python -m india_quant.research.portfolio run --trades FILE.csv.gz [--profile live]

Why: every research result so far is "average net R per trade", with every trade sized against the full Rs 1,00,000
and no limit on how many are open at once (breakout_20d averaged about 40 open positions). This module answers the
question that matters: what would a Rs 1 lakh account have earned, how far would it have fallen, and how does that
compare with buying the Nifty?

How it works (deterministic, no look-ahead):
  * input: a strategy's recorded trades (the engine's own entries, stops and exits; qdata/reports/experiments/*.csv.gz).
    Each trade's path does not depend on its size, so only the SIZE is redone here, under the account's limits.
  * one cash balance. Each session, in this order:
      1. entries dated that session, in the trade file's order (rank order for monthly strategies). Each is sized on
         the account's equity at the previous close: shares = the smallest of risk / (entry - stop), the position cap,
         the largest order, and the cash left above the buffer. It is REFUSED, with the reason recorded, when no whole
         share fits, the position count or the open-risk cap is full, or the symbol is already held;
      2. exits dated that session, at the recorded exit price (entries go first: a same-day exit never funds an entry);
      3. every open position is marked at the session's adjusted close (the last known close if it did not trade).
  * costs: india_quant.costs, dated, each order on its own (intraday when entry and exit share a date, else delivery).
  * prices are split/bonus-adjusted throughout (the engine's own series), so value = shares x price is consistent.

Limits ("profiles"):
  live      the account's limits from config/limits/portfolio.json (the one source the live engine reads), sized and
            gated exactly as the engine does. What the paper engine would really have allowed.
  protocol  the research protocol's sizing (Rs 1,000 risk, 75 % position cap), but on one shared cash balance.

Benchmarks over the same sessions: the Nifty 50 price index (Yahoo ^NSEI, no dividends) and NIFTYBEES (an investable
Nifty 50 ETF; its unadjusted 2019 split is corrected here).

Outputs are evidence about recorded strategies, not a protocol stage: no status moves on them.
"""

import argparse
import bisect
import csv
import datetime as _dt
import gzip
import json
import math
import sys
from pathlib import Path

from .. import costs as C
from .. import protection as PR

REPO = Path(__file__).resolve().parents[2]
QDATA = REPO.parent / "qdata"
CASH_SEGMENTS = ("cash_delivery", "cash_intraday")


# ---------------------------------------------------------------- limits

def _json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def live_limits(repo=REPO, strategy=None):
    """The live engine's limits for `strategy`'s SLEEVE, from the ONE shared file (config/limits/portfolio.json,
    india_quant.limits), sized and gated exactly as the engine does (engine_parity): the sleeve's sizing rule on the
    sleeve's share of the fixed starting capital, and a gate that is full REJECTS the order instead of shrinking it.
    The replay runs on the sleeve's capital; the other sleeves' capital sits in cash (it counts for the cash buffer)."""
    from .. import config as _cfg
    from .. import limits as L
    shared = L.load(repo / "config")
    s = L.sleeve(shared, L.sleeve_of(strategy, shared))
    eng = _cfg.load("engine/engine.json", repo / "config")
    return dict(s, profile="live", engine_parity=True, sleeve=s["name"], capital_share=s["capital_pct"] / 100.0,
                max_order_qty=eng["risk"]["max_order_qty"], risk_per_trade_pct=s["sizing_risk_pct"],
                sources=["config/limits/portfolio.json"])


def protocol_limits(repo=REPO):
    """The research protocol's per-trade sizing, on one shared cash balance and nothing else."""
    s = _json(repo / "config" / "research" / "protocol.json")["execution"]["sizing"]
    return {
        "profile": "protocol",
        "risk_per_trade_pct": 100.0 * s["max_loss_per_trade_inr"] / s["budget"],
        "max_position_pct": s["max_position_pct"],
        "max_order_value": None,
        "max_positions": None,
        "max_open_risk_pct": None,
        "max_gross_exposure_pct": None,
        "min_cash_buffer_pct": 0.0,
        "sources": ["config/research/protocol.json"],
    }


PROFILES = {"live": live_limits, "protocol": protocol_limits}


# ---------------------------------------------------------------- inputs

def _d(x):
    return x if isinstance(x, _dt.date) else _dt.date.fromisoformat(str(x)[:10])


def read_trades(path):
    """A recorded trades file -> list of cash trades (dicts), in file order. Non-cash rows are rejected."""
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    out = []
    for n, r in enumerate(rows):
        if r.get("segment") not in CASH_SEGMENTS:
            raise ValueError("%s row %d: segment %r is not cash; the portfolio simulator covers cash strategies only"
                             % (path, n + 1, r.get("segment")))
        out.append({"n": n, "symbol": r["symbol"], "entry_date": _d(r["entry_date"]), "exit_date": _d(r["exit_date"]),
                    "signal_date": _d(r["signal_date"]) if r.get("signal_date") else None,
                    "entry": float(r["entry"]), "stop": float(r["stop"]) if r.get("stop") not in (None, "") else None,
                    "exit": float(r["exit"]), "exit_why": r.get("exit_why", ""), "reason": r.get("reason", ""),
                    "risk": float(r["risk"]) if r.get("risk") not in (None, "") else None,
                    "weight": float(r["weight"]) if r.get("weight") not in (None, "") else None})
    return out


def read_closes(symbols, start, end, data_root=QDATA):
    """{symbol: (sorted dates, adjusted closes)} from qdata (read only), and the sorted session calendar."""
    import pyarrow.parquet as pq
    t = pq.read_table(Path(data_root) / "processed" / "cash_eq_adjusted.parquet", columns=["date", "symbol", "close"],
                      filters=[("date", ">=", start), ("date", "<=", end)]).to_pydict()
    want = set(symbols)
    cal, series = set(), {}
    for d, s, c in zip(t["date"], t["symbol"], t["close"]):
        cal.add(d)
        if s in want and c is not None:
            series.setdefault(s, []).append((d, float(c)))
    out = {}
    for s, xs in series.items():
        xs.sort()
        out[s] = ([d for d, _ in xs], [c for _, c in xs])
    return out, sorted(cal)


def nifty_index(start, end, data_root=QDATA):
    """{date: Nifty 50 close} (Yahoo ^NSEI, the research protocol's index; a price index without dividends)."""
    from ..data.store import RawStore
    from . import data as RD
    rows, _ = RD.read_index(RawStore(Path(data_root)))
    return {r["d"]: r["c"] for r in rows if start <= r["d"] <= end}


def niftybees(start, end, data_root=QDATA, symbol="NIFTYBEES"):
    """{date: NIFTYBEES close} (or another ETF's), with any unadjusted split (a one-session move beyond 5x either way)
    undone."""
    import pyarrow.parquet as pq
    t = pq.read_table(Path(data_root) / "processed" / "cash_eq_adjusted.parquet", columns=["date", "symbol", "close"],
                      filters=[("symbol", "=", symbol)]).to_pydict()
    out, splits = undo_splits(sorted((d, float(c)) for d, c in zip(t["date"], t["close"]) if c))
    return {d: c for d, c in out.items() if start <= d <= end}, splits


def undo_splits(xs):
    """[(date, close)] sorted -> ({date: close in the latest units}, [(split date, move)]): a one-session move beyond
    4x either way is a split the data did not adjust, so every earlier price is restated in today's units."""
    # 4x either way (found 20 Nov 2026: MOMOMENTUM's 1:5 split of 11 Aug 2022 is a move of exactly 0.2, which a strict
    # "beyond 5x" test missed); no index fund moves 75 % in one session
    splits = [(b[0], b[1] / a[1]) for a, b in zip(xs, xs[1:]) if b[1] / a[1] <= 0.25 or b[1] / a[1] >= 4.0]
    out = {}
    for d, c in xs:
        for d_split, move in splits:
            if d < d_split:
                c *= move
        out[d] = c
    return out, splits


# ---------------------------------------------------------------- the simulation

def _evaluation_window(trades, window):
    if window is None:
        if not trades:
            raise ValueError("an explicit evaluation window is required for a portfolio with no trades")
        return min(t["entry_date"] for t in trades), max(t["exit_date"] for t in trades)
    start, end = window
    if start > end:
        raise ValueError("evaluation window starts after it ends")
    if any(t["entry_date"] < start or t["exit_date"] > end for t in trades):
        raise ValueError("trades must be generated within the evaluation window")
    return start, end


def simulate(trades, closes, calendar, limits, capital=100000.0, schedule=None, protection=False, slip_bps=3.0,
             *, window=None):
    """-> dict(equity=[(date, equity)], fills=[...], refused=[...], positions=[(date, n)]).
    protection: the broker's band on an algo market order (fix plan B6): a next-open entry whose open (the recorded
    entry less its slippage) is beyond the band from the signal day's close is refused as MISSED."""
    entries, exits = {}, {}
    for t in trades:
        entries.setdefault(t["entry_date"], []).append(t)
    start, end = _evaluation_window(trades, window)
    days = [d for d in calendar if start <= d <= end]
    cash = float(capital)
    open_pos = {}                         # trade n -> position dict
    held = {}                             # symbol -> trade n
    equity_series, fills, refused, counts = [], [], [], []
    equity_prev = float(capital)
    costs_total = 0.0
    traded_value = 0.0
    realized, realized_peak = 0.0, 0.0           # the sleeve's closed round trips, net (the broker's pause measure)

    def mark(sym, d, *, include_session=True):
        ds, cs = closes.get(sym, ((), ()))
        search = bisect.bisect_right if include_session else bisect.bisect_left
        i = search(ds, d) - 1
        return cs[i] if i >= 0 else None

    def opening_mark(position, d):
        if position["trade"]["entry_date"] == d:
            return position["entry"]
        prior = mark(position["symbol"], d, include_session=False)
        return prior / position["trade"].get("unit_factor", 1.0) if prior else position["entry"]

    for d in days:
        # 1. entries, in file order, sized on the previous close's equity
        for t in entries.get(d, []):
            why = None
            weighted = t.get("stop") in (None, "") and t.get("weight") not in (None, "")
            # momentum v2 (fix plan B9): no stop; 1 R is the nominal risk the trade carries, and the position is sized
            # to its pre-registered weight of the account (equal or inverse volatility)
            risk_ps = float(t["risk"]) if weighted else t["entry"] - t["stop"]
            open_risk = sum(p["risk"] for p in open_pos.values())
            gross = sum(p["shares"] * opening_mark(p, d) for p in open_pos.values())
            if protection and t.get("signal_date") and t["signal_date"] < d:
                ref = mark(t["symbol"], t["signal_date"])
                if ref is not None: ref /= t.get("unit_factor", 1.0)
                if ref and PR.missed("cash", ref, t["entry"] / (1 + slip_bps / 1e4)):
                    refused.append({"date": d.isoformat(), "symbol": t["symbol"],
                                    "reason": "missed: opened beyond the protection band"})
                    continue
            if t["symbol"] in held:
                why = "symbol already held"
            elif risk_ps <= 0:
                why = "entry at or below the stop"
            elif limits["max_positions"] is not None and len(open_pos) >= limits["max_positions"]:
                why = "position count full (%d)" % limits["max_positions"]
            if why is None and limits.get("engine_parity"):
                unreal = sum(p["shares"] * (opening_mark(p, d) - p["entry"]) - p["cost_in"]
                             for p in open_pos.values())
                dd = max(0.0, realized_peak - (realized + unreal))
                shares, binding, why = _engine_size(t, risk_ps, limits, capital, cash, open_risk, gross, dd)
            elif why is None:
                eq = equity_prev
                caps = {"risk": eq * limits["risk_per_trade_pct"] / 100.0 / risk_ps,
                        "position cap": eq * limits["max_position_pct"] / 100.0 / t["entry"],
                        "cash": (cash - eq * limits["min_cash_buffer_pct"] / 100.0) / (t["entry"] * 1.002)}
                if limits["max_order_value"]:
                    caps["largest order"] = limits["max_order_value"] / t["entry"]
                if weighted:
                    caps["weight"] = eq * float(t["weight"]) / t["entry"]
                if limits["max_open_risk_pct"] is not None:
                    caps["open-risk cap"] = (eq * limits["max_open_risk_pct"] / 100.0 - open_risk) / risk_ps
                if limits["max_gross_exposure_pct"] is not None:
                    caps["gross exposure"] = (eq * limits["max_gross_exposure_pct"] / 100.0 - gross) / t["entry"]
                binding = min(caps, key=caps.get)
                shares = int(math.floor(max(0.0, caps[binding])))
                if shares < 1:
                    why = "no whole share fits (%s)" % binding
            if why:
                refused.append({"date": d.isoformat(), "symbol": t["symbol"], "reason": why})
                continue
            value = shares * t["entry"]
            same_day_exit = t["entry_date"] == t["exit_date"] and t.get("exit_why") != "data ended"
            seg = "cash_intraday" if same_day_exit else "cash_delivery"
            cost = C.order_costs(seg, d, "buy", value, schedule).total
            if value + cost > cash:
                refused.append({"date": d.isoformat(), "symbol": t["symbol"],
                                "reason": "insufficient cash in sleeve after fees"})
                continue
            cash -= value + cost
            costs_total += cost
            traded_value += value
            open_pos[t["n"]] = {"symbol": t["symbol"], "shares": shares, "entry": t["entry"], "seg": seg,
                                "risk": shares * risk_ps, "trade": t, "cost_in": cost, "binding": binding}
            held[t["symbol"]] = t["n"]
            if t.get("exit_why") != "data ended":
                k = bisect.bisect_left(days, t["exit_date"])
                if k < len(days):
                    exits.setdefault(days[k], []).append(t["n"])
        # 2. exits at their recorded prices
        for n in exits.pop(d, []):
            p = open_pos.pop(n)
            held.pop(p["symbol"], None)
            value = p["shares"] * p["trade"]["exit"]
            cost = C.order_costs(p["seg"], d, "sell", value, schedule).total
            cash += value - cost
            costs_total += cost
            traded_value += value
            realized += value - p["shares"] * p["entry"] - p["cost_in"] - cost
            realized_peak = max(realized_peak, realized)
            fills.append({"symbol": p["symbol"], "entry_date": p["trade"]["entry_date"].isoformat(),
                          "exit_date": d.isoformat(), "shares": p["shares"], "entry": p["entry"],
                          "exit": p["trade"]["exit"], "binding": p["binding"],
                          "net": round(value - p["shares"] * p["entry"] - p["cost_in"] - cost, 2)})
        # 3. mark to market at the close
        mtm = sum(p["shares"] * ((mark(p["symbol"], d) / p["trade"].get("unit_factor", 1.0)) if mark(p["symbol"], d) else p["entry"]) for p in open_pos.values())
        equity_prev = cash + mtm
        equity_series.append((d, equity_prev, mtm))
        counts.append(len(open_pos))
    return {"equity": equity_series, "fills": fills, "refused": refused, "positions": counts, "cash_end": cash,
            "costs": round(costs_total, 2), "traded_value": round(traded_value, 2), "open_at_end": len(open_pos)}


def _engine_size(t, risk_ps, L_, capital, cash, open_risk, gross, drawdown=0.0):
    """The live engine's way (engine/engine.py _size, engine/risk.py, risk/engine.py): size by the sleeve's sizing rule,
    then reject when a gate is full. `capital` is the SLEEVE's capital (its share of the starting capital, as the engine
    computes it); the cash buffer is the account's, and the other sleeves' capital is idle cash. `drawdown`: the sleeve's
    fall from its realized peak (the broker's measure), rupees. -> (shares, binding, reason or None)."""
    from .. import limits as L
    share = L_.get("capital_share", 1.0)
    if L_.get("drawdown_pause_pct") and 100.0 * drawdown / capital > L_["drawdown_pause_pct"]:
        return 0, None, "sleeve paused at its drawdown limit (%s %%)" % L_["drawdown_pause_pct"]
    caps = {"position cap": capital * L_["max_position_pct"] / 100.0 / t["entry"],
            "largest order": L_["max_order_value"] / t["entry"]}
    if L_.get("sizing") == "risk":
        caps["risk"] = capital * L_["sizing_risk_pct"] / 100.0 / risk_ps
    weighted = t.get("stop") is None and t.get("weight") is not None
    if weighted:
        caps["weight"] = capital * float(t["weight"]) / t["entry"]
        if L_.get("max_order_qty") is not None:
            caps["quantity"] = L_["max_order_qty"]
        binding = min(caps, key=caps.get)
        shares = math.floor(caps[binding])
    else:
        binding = min(caps, key=caps.get)
        shares = L.position_size(capital, t["entry"], t["stop"], L_, L_.get("max_order_qty"))
    if shares < 1:
        return 0, None, "no whole share fits (%s)" % binding
    value, risk = shares * t["entry"], shares * risk_ps

    def pct(x):
        return 100.0 * x / capital

    def lowest(*keys):
        vals = [L_[k] for k in keys if L_.get(k) is not None]
        return min(vals) if vals else None

    cap_x = lowest("max_gross_exposure_pct", "max_strategy_exposure_pct")
    if cap_x is not None and pct(gross + value) > cap_x:
        return 0, None, "exposure cap full (%s %%)" % cap_x
    cap_r = lowest("max_open_risk_pct", "max_strategy_risk_pct")
    if cap_r is not None and pct(open_risk + risk) > cap_r:
        return 0, None, "open-risk cap full (%s %%)" % cap_r
    if L_.get("max_risk_per_trade_pct") is not None and pct(risk) > L_["max_risk_per_trade_pct"]:
        return 0, None, "risk per trade over the limit"
    account = capital / share
    if value * 1.002 > cash + (account - capital) - account * L_["min_cash_buffer_pct"] / 100.0:
        return 0, None, "cash below the buffer"
    return shares, binding, None


# ---------------------------------------------------------------- metrics

def metrics(series, capital=None):
    """series = [(date, value)] -> CAGR, max drawdown, Sharpe, Sortino, Calmar (daily returns, no risk-free rate)."""
    if len(series) < 2:
        return {}
    d0, v0 = series[0]
    d1, v1 = series[-1]
    base = capital if capital else v0
    years = (d1 - d0).days / 365.25
    rets = [b[1] / a[1] - 1 for a, b in zip(series, series[1:]) if a[1] > 0]
    mean = sum(rets) / len(rets)
    sd = math.sqrt(sum((r - mean) ** 2 for r in rets) / (len(rets) - 1)) if len(rets) > 1 else 0.0
    down = math.sqrt(sum(min(r, 0.0) ** 2 for r in rets) / len(rets)) if rets else 0.0
    peak, dd, dd_start, worst = base, 0.0, d0, (0.0, d0, d0)
    longest, run_start = 0, None
    for d, v in series:
        if v >= peak:
            if run_start is not None:
                longest = max(longest, (d - run_start).days)
            peak, run_start = v, None
        else:
            run_start = run_start or d
            if 1 - v / peak > worst[0]:
                worst = (1 - v / peak, run_start, d)
    if run_start is not None:
        longest = max(longest, (d1 - run_start).days)
    cagr = (v1 / base) ** (1 / years) - 1 if years > 0 and v1 > 0 else None
    return {"start": d0.isoformat(), "end": d1.isoformat(), "final": round(v1, 2),
            "total_return_pct": round(100 * (v1 / base - 1), 2),
            "cagr_pct": round(100 * cagr, 2) if cagr is not None else None,
            "max_drawdown_pct": round(100 * worst[0], 2), "max_drawdown_trough": worst[2].isoformat(),
            "longest_underwater_days": longest,
            "sharpe": round(mean / sd * math.sqrt(252), 2) if sd > 0 else None,
            "sortino": round(mean / down * math.sqrt(252), 2) if down > 0 else None,
            "calmar": round(cagr / worst[0], 2) if cagr is not None and worst[0] > 0 else None,
            "volatility_pct": round(100 * sd * math.sqrt(252), 2)}


def beta_corr(series, bench):
    """Daily beta and correlation of the account against a benchmark {date: value}, on common sessions."""
    pts = [(d, v, bench[d]) for d, v in series if d in bench]
    if len(pts) < 30:
        return None, None
    a = [y[1] / x[1] - 1 for x, y in zip(pts, pts[1:])]
    b = [y[2] / x[2] - 1 for x, y in zip(pts, pts[1:])]
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    cov = sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (len(a) - 1)
    va = sum((x - ma) ** 2 for x in a) / (len(a) - 1)
    vb = sum((y - mb) ** 2 for y in b) / (len(b) - 1)
    if va <= 0 or vb <= 0:
        return None, None
    return round(cov / vb, 2), round(cov / math.sqrt(va * vb), 2)


def evaluate(trades, limits, data_root=QDATA, capital=100000.0, schedule=None, benches=None, protection=False,
             *, window=None):
    """Simulate one strategy's trades and score it against the benchmarks. -> report dict. With a sleeve profile the
    account is the sleeve: `capital` x its share (the rest of the account is the other sleeves')."""
    capital = capital * limits.get("capital_share", 1.0)
    start, end = _evaluation_window(trades, window)
    closes, cal = read_closes({t["symbol"] for t in trades}, start, end, data_root)
    sim = simulate(trades, closes, cal, limits, capital, schedule, protection, window=(start, end))
    eq = [(d, v) for d, v, _ in sim["equity"]]
    if not eq:
        raise ValueError("no market sessions in the evaluation window")
    # the account starts at `capital` the session before its first entry
    first = eq[0][0]
    eq_full = [(first - _dt.timedelta(days=1), capital)] + eq
    out = {"limits": limits, "capital": capital, "trades_offered": len(trades), "trades_taken": len(sim["fills"]) + sim["open_at_end"], "trades_closed": len(sim["fills"]),
           "trades_refused": len(sim["refused"]), "open_at_end": sim["open_at_end"],
           "refused_by_reason": {}, "binding_limit": {}, "account": metrics(eq_full, capital),
           "avg_positions": round(sum(sim["positions"]) / len(sim["positions"]), 2) if sim["positions"] else 0,
           "max_positions": max(sim["positions"]) if sim["positions"] else 0,
           "avg_invested_pct": round(100 * sum(m / v for _, v, m in sim["equity"] if v > 0) / len(sim["equity"]), 1),
           "costs_inr": sim["costs"], "turnover_x_per_year": None, "benchmarks": {}}
    years = max((eq[-1][0] - eq[0][0]).days / 365.25, 1e-9)
    out["turnover_x_per_year"] = round(sim["traded_value"] / 2 / capital / years, 2)
    for r in sim["refused"]:
        k = r["reason"].split(" (")[0]
        out["refused_by_reason"][k] = out["refused_by_reason"].get(k, 0) + 1
    missed = out["refused_by_reason"].get("missed: opened beyond the protection band", 0)
    out["missed_beyond_band"] = missed
    out["missed_rate_pct"] = round(100.0 * missed / len(trades), 2) if trades else None
    out["schedule"] = schedule or C.DEFAULT
    for f in sim["fills"]:
        out["binding_limit"][f["binding"]] = out["binding_limit"].get(f["binding"], 0) + 1
    benches = benches if benches is not None else load_benchmarks(start, end, data_root)
    days = [d for d, _ in eq]
    for name, series in benches.items():
        pts = [(d, series[d]) for d in days if d in series]
        if len(pts) < 2:
            continue
        scaled = [(d, capital * v / pts[0][1]) for d, v in pts]
        m = metrics(scaled, capital)
        beta, corr = beta_corr(eq, series)
        m.update(beta=beta, correlation=corr)
        out["benchmarks"][name] = m
        if out["account"].get("cagr_pct") is not None and m.get("cagr_pct") is not None:
            m["account_excess_cagr_pct"] = round(out["account"]["cagr_pct"] - m["cagr_pct"], 2)
    out["equity_monthly"] = _monthly(eq)
    return out


def load_benchmarks(start, end, data_root=QDATA):
    out = {}
    try:
        out["Nifty 50 (price index)"] = nifty_index(start, end, data_root)
    except Exception as e:                                   # report, do not invent
        out["Nifty 50 (price index)"] = {}
        print("warning: no Nifty 50 index: %s" % e, file=sys.stderr)
    try:
        out["NIFTYBEES"] = niftybees(start, end, data_root)[0]
    except Exception as e:
        out["NIFTYBEES"] = {}
        print("warning: no NIFTYBEES: %s" % e, file=sys.stderr)
    try:   # Nifty200 Momentum 30 (Motilal Oswal ETF), listed 17 Feb 2022: compared only where it traded (fix plan B9)
        out["MOMOMENTUM (Nifty200 Momentum 30 ETF)"] = niftybees(start, end, data_root, "MOMOMENTUM")[0]
    except Exception as e:
        out["MOMOMENTUM (Nifty200 Momentum 30 ETF)"] = {}
        print("warning: no MOMOMENTUM: %s" % e, file=sys.stderr)
    return out


def _monthly(eq):
    m = {}
    for d, v in eq:
        m["%04d-%02d" % (d.year, d.month)] = round(v, 2)
    return m


# ---------------------------------------------------------------- rescoring every recorded cash strategy

BASE_KINDS = ("reference", "development", "revision_development")


def recorded_cash_runs(experiments=REPO / "research" / "experiments.jsonl", repo=REPO):
    """The LATEST base-rules run of each cash strategy version with a saved trades file. -> [(key, record, path)]."""
    latest = {}
    for line in Path(experiments).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if r.get("kind") in BASE_KINDS and r.get("trades_file"):
            latest[r["strategy"]] = r
    out = []
    for k in sorted(latest):
        r = latest[k]
        p = (repo / r["trades_file"].replace("\\", "/")).resolve()
        if not p.exists():
            continue
        with gzip.open(p, "rt", encoding="utf-8") as fh:
            first = next(csv.DictReader(fh), None)
        if first and first.get("segment") in CASH_SEGMENTS:
            out.append((k, r, p))
    return out


RECOST = ("kotak_neo:api", "kotak_neo:app")      # fix plan B5: the live profile re-costed on Kotak's tariff (secondary)


def rescore(profiles=("live", "protocol"), data_root=QDATA, capital=100000.0):
    runs = recorded_cash_runs()
    if not runs:
        raise SystemExit("no recorded cash trades files found")
    results = []
    bench_cache = {}
    for key, rec, path in runs:
        trades = read_trades(path)
        span = (min(t["entry_date"] for t in trades), max(t["exit_date"] for t in trades))
        if span not in bench_cache:
            bench_cache[span] = load_benchmarks(span[0], span[1], data_root)
        row = {"strategy": key, "record": rec["id"], "kind": rec["kind"], "trades_file": str(path.name),
               "period": rec.get("period"), "avg_net_r_recorded": (rec.get("metrics") or {}).get("avg_r_net"),
               "profiles": {}}
        for prof in profiles:
            lim = PROFILES[prof](strategy=key) if prof == "live" else PROFILES[prof]()
            row["profiles"][prof] = evaluate(trades, lim, data_root, capital, benches=bench_cache[span])
            print("%-26s %-8s CAGR %7s%%  MaxDD %6s%%  Sharpe %5s  taken %d / %d" % (
                key, prof, row["profiles"][prof]["account"].get("cagr_pct"),
                row["profiles"][prof]["account"].get("max_drawdown_pct"), row["profiles"][prof]["account"].get("sharpe"),
                row["profiles"][prof]["trades_taken"], len(trades)), flush=True)
        row["recost"] = {}
        for sch in RECOST:
            rep = evaluate(trades, PROFILES["live"](strategy=key), data_root, capital, schedule=sch,
                           benches=bench_cache[span])
            row["recost"][sch] = {"cagr_pct": rep["account"].get("cagr_pct"), "sharpe": rep["account"].get("sharpe"),
                                  "max_drawdown_pct": rep["account"].get("max_drawdown_pct"), "costs_inr": rep["costs_inr"],
                                  "trades_taken": rep["trades_taken"]}
        results.append(row)
    return results


def render(results, capital=100000.0):
    def g(x, k):
        v = x.get(k)
        return "-" if v is None else v

    lines = [
        "# Every recorded cash strategy, re-scored on one Rs 1 lakh account",
        "",
        "Generated by `python -m india_quant.research.portfolio rescore` (fix plan B1). Each strategy's **own recorded "
        "trades** (the latest base-rules run with a saved trades file) are replayed on one cash balance of Rs %s, sized "
        "under each limits profile; trades that do not fit are refused. Costs: `zerodha_nse`, dated, per order, unless "
        "named (see the Kotak section). "
        "**This is a re-scoring of recorded runs, not a protocol stage: no status moves on it.**" % format(int(capital), ","),
        "",
        "* **live**: the limits of the strategy's SLEEVE from `config/limits/portfolio.json` (the one source the engine, "
        "the paper broker and the intraday runtime also read), sized and gated exactly as the engine does, on the "
        "sleeve's own capital (portfolio 70 %, trading 30 % of Rs 1 lakh): what it would really have allowed. CAGR and "
        "drawdown are of that sleeve's capital.",
        "* **protocol**: the research sizing (Rs 1,000 risk, 75 % position cap) on one shared cash balance.",
        "* Benchmarks over the same sessions: Nifty 50 price index (no dividends) and NIFTYBEES (investable, split "
        "corrected).",
        "* Sharpe and Sortino from daily account returns, no risk-free rate. Development-period runs only "
        "(signals 2020-07-01 to 2025-10-31); the holdout is not read.",
        "* Entries fill at the next open: a daily order is sent after the open, at the opening price (the user's "
        "decision of 18 Nov 2026), so the broker's protection band (fix plan B6) never turns a gap into a missed trade. "
        "Measured from the signal close instead (an order sent overnight), 20-33 % of these entries would have been "
        "missed (`simulate(..., protection=True)`).",
        "",
    ]
    for prof in ("live", "protocol"):
        lines += ["## Profile: %s" % prof, "",
                  "| strategy | CAGR % | max DD % | Sharpe | Calmar | NIFTYBEES CAGR % | excess CAGR % | beta | "
                  "trades taken / offered | avg positions | invested % | costs Rs | recorded avg net R |",
                  "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        rows = sorted(results, key=lambda r: -(r["profiles"][prof]["account"].get("cagr_pct") or -999))
        for r in rows:
            p = r["profiles"][prof]
            a = p["account"]
            b = p["benchmarks"].get("NIFTYBEES", {})
            lines.append("| %s | %s | %s | %s | %s | %s | %s | %s | %d / %d | %s | %s | %s | %s |" % (
                r["strategy"] + (" (%s sleeve, Rs %s)" % (p["limits"]["sleeve"], format(int(p["capital"]), ","))
                                 if p["limits"].get("sleeve") else ""), g(a, "cagr_pct"), g(a, "max_drawdown_pct"), g(a, "sharpe"), g(a, "calmar"),
                g(b, "cagr_pct"), g(b, "account_excess_cagr_pct"), g(b, "beta"), p["trades_taken"],
                p["trades_offered"], p["avg_positions"], p["avg_invested_pct"], format(int(p["costs_inr"]), ","),
                "-" if r["avg_net_r_recorded"] is None else r["avg_net_r_recorded"]))
        lines.append("")
    lines += ["## Why trades were refused (live profile)", "", "| strategy | refused | by reason |", "| --- | --- | --- |"]
    for r in results:
        p = r["profiles"]["live"]
        lines.append("| %s | %d | %s |" % (r["strategy"], p["trades_refused"],
                                          ", ".join("%s %d" % kv for kv in sorted(p["refused_by_reason"].items())) or "-"))
    lines += ["", "## The live profile re-costed on Kotak Neo's tariff (fix plan B5)", "",
              "Kotak's rows are its published tariff read on 2026-11-18, applied back to 2020 (`config/costs/kotak_neo.json`, "
              "**secondary** until a real contract note reconciles). Research stays on `zerodha_nse` until then.", "",
              "| strategy | zerodha_nse CAGR % | kotak_neo:api CAGR % | kotak_neo:app CAGR % | costs Rs (zerodha / api / app) |",
              "| --- | --- | --- | --- | --- |"]
    for r in results:
        z, k = r["profiles"]["live"], r.get("recost") or {}
        a, b = k.get("kotak_neo:api", {}), k.get("kotak_neo:app", {})
        lines.append("| %s | %s | %s | %s | %s / %s / %s |" % (
            r["strategy"], g(z["account"], "cagr_pct"), g(a, "cagr_pct"), g(b, "cagr_pct"), format(int(z["costs_inr"]), ","),
            format(int(a.get("costs_inr") or 0), ","), format(int(b.get("costs_inr") or 0), ",")))
    lines += ["", "## Sources", ""]
    lines += ["* %s: record %s (%s), `%s`" % (r["strategy"], r["record"], r["kind"], r["trades_file"]) for r in results]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m india_quant.research.portfolio", description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("rescore", help="re-score every recorded cash strategy")
    a1.add_argument("--data-root", default=str(QDATA))
    a1.add_argument("--out", default=str(REPO / "research" / "PORTFOLIO_RESCORE.md"))
    a2 = sub.add_parser("run", help="one trades file")
    a2.add_argument("--trades", required=True)
    a2.add_argument("--profile", choices=sorted(PROFILES), default="live")
    a2.add_argument("--data-root", default=str(QDATA))
    a = ap.parse_args(argv)
    if a.cmd == "run":
        rep = evaluate(read_trades(a.trades), PROFILES[a.profile](), Path(a.data_root))
        print(json.dumps({k: v for k, v in rep.items() if k != "equity_monthly"}, indent=1, default=str))
        return 0
    res = rescore(data_root=Path(a.data_root))
    out = Path(a.out)
    out.write_text(render(res), encoding="utf-8", newline="\n")
    out.with_suffix(".json").write_text(json.dumps(res, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    print("wrote %s" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
