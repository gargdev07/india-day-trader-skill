"""Historical evaluation of the intraday candidates on recorded 5-minute bars. Research only: it approves nothing.

python -m india_quant.intraday research [--symbols A,B | --top 40 --data-root ../qdata] [--strategy ID] [--offline DIR]

Data: Yahoo's public chart endpoint (SYMBOL.NS, 60 days of 5-minute bars; the trader-backtest skill's loader and its
day cache, kept outside the repository in ../intraday_research/yahoo5m). Yahoo's bars are not Kotak's and are not
audited; a missing bar stays missing (the day is skipped for that instrument when the opening range is incomplete).

The simulation is deliberately conservative and uses only what was known at each bar:
  * the candidate's rule sees the completed candle and the instrument's completed history (the same function the live
    runtime calls), and the harness hands it nothing else: test_strategy_research checks that changing any later bar
    changes no earlier decision
  * entry at the NEXT bar's open plus slippage (never the signal candle's close); an entry whose open is at or below
    the stop is not taken
  * a bar that touches both the stop and the target counts as the stop; a gap through the stop exits at the open
  * the time exit is the open of the square-off bar (15:10) less slippage
  * NSE intraday charges (india_quant.costs, cash_intraday) on both orders; the size risks a fixed amount per trade,
    capped by the capital
Results are in R (the planned risk): gross, net of costs and slippage, with a resampled 90% range for the net mean.

A 60-day sample is far too short to approve anything: the verdict is at best "worth forward paper testing".
"""

import datetime as _dt
import importlib.util
import math
import random
from pathlib import Path

from .. import costs as C
from . import strategies as S

REPO = Path(__file__).resolve().parents[2]
CACHE = REPO.parent / "intraday_research" / "yahoo5m"
BARS = 75                                  # 09:15 .. 15:25, five-minute bars


def _backtest_module():
    spec = importlib.util.spec_from_file_location("trader_backtest", REPO / "trader-backtest" / "backtest.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def load_days(symbols, offline=None, cache=CACHE, before=None):
    """-> ({symbol: {date: [candle or None] * 75}}, {symbol: problem}). Candles in the strategies' shape."""
    bt = _backtest_module()
    before = before or _dt.date.today()
    out, problems = {}, {}
    for s in symbols:
        try:
            text = bt.load_chart(s, offline=offline, cache=str(cache))
            days = bt.sessions(text, s, before)
        except Exception as e:
            problems[s] = str(e)
            continue
        ist = _dt.timezone(_dt.timedelta(hours=5, minutes=30))
        conv = {}
        for d, bars in days.items():
            row = []
            for k, b in enumerate(bars):
                if b is None:
                    row.append(None)
                    continue
                start = _dt.datetime.combine(d, _dt.time(9, 15), ist) + _dt.timedelta(minutes=5 * k)
                row.append({"start": start, "o": b["o"], "h": b["h"], "l": b["l"], "c": b["c"],
                            "v": b["v"] if b["v"] else None, "quality": []})
            conv[d] = row
        out[s] = conv
    return out, problems


def _tick(px):
    from ..strategy.sim import tick_size
    return float(tick_size(px))


def simulate_day(rule, params, bars, risk_rupees=1000.0, capital=100000.0, slip_bps=3.0, square_off="15:10"):
    """One instrument, one day: the rule over the completed candles, at most one trade. -> trade dict or None.
    `bars`: [candle or None] * 75 for the day. A candle is handed to the rule only after it is complete, with only the
    completed candles before it."""
    hh, mm = map(int, square_off.split(":"))
    so_k = (hh * 60 + mm - (9 * 60 + 15)) // 5
    prior = []
    for k, c in enumerate(bars):
        if c is None:
            continue
        d = rule(c, list(prior), params)
        prior.append(c)
        if d is None:
            continue
        if k + 1 >= so_k:
            return None
        nxt = bars[k + 1]
        if nxt is None:
            return {"skipped": "no bar after the signal", "signal_at": c["start"]}
        slip = slip_bps / 10000
        entry = nxt["o"] * (1 + slip)
        stop, target = d["stop"], d["target"]
        if entry <= stop:
            return {"skipped": "opened at or below the stop", "signal_at": c["start"]}
        risk = entry - stop
        qty = int(min(risk_rupees / risk, capital / entry))
        if qty < 1:
            return {"skipped": "risk per share above the per-trade risk", "signal_at": c["start"]}
        exit_px, why, exit_at = None, None, None
        for j in range(k + 1, so_k + 1):
            b = bars[j] if j < len(bars) else None
            if b is None:
                continue
            if j == so_k:
                exit_px, why, exit_at = b["o"] * (1 - slip), "time", b["start"]
                break
            lo_hit = b["l"] <= stop
            hi_hit = b["h"] >= target
            if lo_hit:                                   # stop first, including a bar that touched both
                exit_px, why, exit_at = min(b["o"], stop) * (1 - slip), "stop", b["start"]
                break
            if hi_hit:
                exit_px, why, exit_at = max(b["o"], target), "target", b["start"]
                break
        if exit_px is None:
            last = next((b for b in reversed(bars[k + 1:so_k + 1]) if b is not None), None)
            if last is None:
                return {"skipped": "no bar to exit on", "signal_at": c["start"]}
            exit_px, why, exit_at = last["c"] * (1 - slip), "time (last bar)", last["start"]
        gross = (exit_px - entry) * qty
        cost, _ = C.round_trip("cash_intraday", c["start"].date(), entry * qty, exit_px * qty)
        planned = risk * qty
        return {"date": c["start"].date(), "signal_at": c["start"], "entry": round(entry, 2), "stop": stop,
                "target": target, "exit": round(exit_px, 2), "exit_reason": why, "exit_at": exit_at, "qty": qty,
                "gross_r": gross / planned, "net_r": (gross - cost) / planned, "costs": round(cost, 2),
                "reason": d["reason"]}
    return None


def backtest(rule, params, data, **kw):
    trades, skipped = [], []
    for sym, days in sorted(data.items()):
        for d, bars in sorted(days.items()):
            t = simulate_day(rule, params, bars, **kw)
            if t is None:
                continue
            t["symbol"] = sym
            (skipped if "skipped" in t else trades).append(t)
    return trades, skipped


def bootstrap(xs, n=2000, seed=20261115):
    if len(xs) < 10:
        return None
    rng = random.Random(seed)
    means = sorted(sum(rng.choice(xs) for _ in xs) / len(xs) for _ in range(n))
    return [round(means[int(0.05 * n)], 3), round(means[int(0.95 * n)], 3)]


def summary(trades, skipped, sessions, symbols):
    net = [t["net_r"] for t in trades]
    gross = [t["gross_r"] for t in trades]
    by_month = {}
    for t in trades:
        by_month.setdefault(t["date"].strftime("%Y-%m"), []).append(t["net_r"])
    rng = bootstrap(net)
    n = len(trades)
    verdict = ("no evidence: no trades" if not n else
               "insufficient evidence: %d trades (at least 100 are needed before any judgement)" % n if n < 100 else
               "no edge: the net mean's 90%% range %s includes or is below zero" % rng if rng and rng[0] <= 0 else
               "worth forward paper testing only: a positive in-sample net mean on %d trades over a short window "
               "(NOT approval evidence)" % n)
    return {"trades": n, "skipped": len(skipped), "symbols": symbols, "sessions": sessions,
            "win_rate": round(sum(1 for x in net if x > 0) / n, 3) if n else None,
            "avg_gross_r": round(sum(gross) / n, 3) if n else None, "avg_net_r": round(sum(net) / n, 3) if n else None,
            "net_r_90pct_range": rng, "costs_rupees": round(sum(t["costs"] for t in trades), 2),
            "exits": {k: sum(1 for t in trades if t["exit_reason"] == k) for k in {t["exit_reason"] for t in trades}},
            "by_month_avg_net_r": {m: round(sum(v) / len(v), 3) for m, v in sorted(by_month.items())},
            "verdict": verdict}


REGISTRY_INTRADAY = ("orb_15m", "vwap_reclaim", "intraday_mean_reversion", "gap_and_go")
ALL_INTRADAY = ("intraday_orb", "intraday_orb_volume", "intraday_vwap_reclaim") + REGISTRY_INTRADAY


def strategy_params(strategy_id, intraday_cfg=None):
    """(rule, params) for any of the seven intraday strategies: the runtime's candidates, intraday_orb, and the four
    registered library strategies (their own session_signal, through strategies.registry_rule)."""
    if strategy_id in REGISTRY_INTRADAY:
        return S.registry_rule(strategy_id), {"timeframe": "5m"}
    if strategy_id == "intraday_orb":
        from .runtime import load_intraday_config
        cfg = intraday_cfg or load_intraday_config()
        s = [x for x in cfg["strategies"] if x["id"] == strategy_id][0]
        return S.opening_range_rule, dict(s.get("params") or {}, timeframe=s["timeframe"], target_r=2.0)
    return candidate_params(strategy_id, intraday_cfg)


def previous_closes_by_date(symbols, data_root):
    """{symbol: {date: the previous session's NSE close}} from qdata (read only), for gap_and_go. {} when unreadable."""
    p = Path(data_root) / "processed" / "cash_eq_adjusted.parquet" if data_root else None
    if p is None or not p.exists() or not symbols:
        return {}
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    t = pq.read_table(p, columns=["date", "symbol", "close_raw"])
    t = t.filter(pc.is_in(t["symbol"], value_set=pa.array(sorted(symbols)))).to_pydict()
    rows = {}
    for d, s, c in zip(t["date"], t["symbol"], t["close_raw"]):
        rows.setdefault(s, []).append((d, c))
    out = {}
    for s, xs in rows.items():
        xs.sort()
        out[s] = {xs[i][0]: xs[i - 1][1] for i in range(1, len(xs))}
    return out


def backtest_by_symbol(rule, params, data, prev_closes=None, **kw):
    """backtest(), with each symbol's previous closes in params (gap_and_go needs them)."""
    trades, skipped = [], []
    for sym, days in sorted(data.items()):
        p = dict(params, prev_close_by_date=(prev_closes or {}).get(sym, {}))
        for d, bars in sorted(days.items()):
            t = simulate_day(rule, p, bars, **kw)
            if t is None:
                continue
            t["symbol"] = sym
            (skipped if "skipped" in t else trades).append(t)
    return trades, skipped


def candidate_params(strategy_id, intraday_cfg=None):
    from .runtime import load_intraday_config
    cfg = intraday_cfg or load_intraday_config()
    s = [x for x in cfg["strategies"] if x["id"] == strategy_id][0]
    # Yahoo reports no volume for the 09:15 bar: research allows that ONE missing volume (the VWAP then starts at 09:20
    # and the opening range's mean volume uses its other bars). Live Kotak volumes come from the cumulative volume, and
    # the live configuration allows none.
    return S.CANDIDATE_RULES[s["type"]], dict(s.get("params") or {}, timeframe=s["timeframe"], allow_missing_volume=1)
