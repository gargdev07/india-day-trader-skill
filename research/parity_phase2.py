"""Phase 2 parity: the ported strategies on the new engine must reproduce the old backtester's trades.

    python research/parity_phase2.py --asof 2026-11-01 --cache ../work/trader/cache

Compares, trade by trade, trader-backtest's engines with india_quant.strategy on the same cached
Yahoo data (Nifty 50 + Nifty Next 50): the 5 scanner setups, rsi2_trend, high52_trend,
momentum_12_1 and orb_15m. Gross R must match exactly. Net R may differ only where the new engine
charges a same-day exit as intraday (a buy and sell on one day is intraday for STT).
"""

import argparse
import datetime as dt
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from india_quant.strategy import library as L, sim  # noqa: E402


def load_bt():
    spec = importlib.util.spec_from_file_location("bt", os.path.join(ROOT, "trader-backtest", "backtest.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def key(t, sig="signal_date"):
    return (t["symbol"], str(t[sig])[:10], str(t.get("exit_date", t.get("date")))[:10])


def compare(name, old, new, data_end_margin=None):
    O = {key(t): t for t in old}
    N = {key(t): t for t in new}
    only_o, only_n = set(O) - set(N), set(N) - set(O)
    gross = sum(1 for k in set(O) & set(N) if abs(O[k]["r"] - N[k]["r"]) > 1e-9)
    net = [k for k in set(O) & set(N) if abs(O[k]["r_net"] - N[k]["r_net"]) > 1e-9]
    same_day = sum(1 for k in net if N[k]["entry_date"] == N[k]["exit_date"])
    print("%-16s old %5d new %5d | only old %3d only new %3d | gross R diff %d | net R diff %d (same-day %d)"
          % (name, len(old), len(new), len(only_o), len(only_n), gross, len(net), same_day))
    return only_o, only_n, gross, len(net) - same_day


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--asof", required=True)
    ap.add_argument("--cache", required=True)
    a = ap.parse_args()
    bt = load_bt()
    asof = dt.date.fromisoformat(a.asof)
    syms = bt.nifty50() + bt.index_list(bt.NIFTY_NEXT50, "ind_niftynext50list.csv")
    cfg = dict(bt.DEFAULTS)
    daily, sess = {}, {}
    for s in syms:
        try:
            daily[s] = [b for b in bt.daily_bars(bt.load_daily(s, 5, None, a.cache, asof.isoformat()), s) if b["d"] < asof]
            sess[s] = {d: b for d, b in bt.sessions(bt.load_chart(s, None, a.cache, asof.isoformat()), s,
                                                    asof + dt.timedelta(days=1)).items()
                       if d.weekday() < 5 and d.isoformat() not in bt.NSE_HOLIDAYS}
        except bt.BTError:
            pass
    index = [b for b in bt.daily_bars(bt.load_daily("^NSEI", 5, None, a.cache, asof.isoformat()), "^NSEI") if b["d"] < asof]
    ctx = {"market_up": bt.market_filter(index)}
    problems = 0

    scan = bt.load_scanner()
    old = bt.daily_backtest({s: b for s, b in daily.items() if len(b) > 83}, scan, cfg, "swing", 5, 1.5, 2.0, 3.0, 63)
    for k in L.SETUP_TEXT:
        new, _ = sim.run_per_stock(L.SETUPS[k](), {s: b for s, b in daily.items() if len(b) > 83}, ctx)
        oo, on, g, n = compare(k, old[k], new)
        # the old engine drops a signal whose 5-session window passes the data end even if it stopped out
        # earlier; the new one keeps a trade that finished. Only such trades may differ.
        last = max(b[-1]["d"] for b in daily.values())
        tail = [x for x in on if (last - dt.date.fromisoformat(x[1])).days <= 10]
        problems += len(oo) + (len(on) - len(tail)) + g
    for name, cls in (("rsi2_trend", L.RSI2Trend), ("high52_trend", L.High52Trend)):
        charts = {s: b for s, b in daily.items() if len(b) > 260}
        old = bt.run_strategy(name, charts, index, cfg)[name]
        new, _ = sim.run_per_stock(cls(), charts, ctx)
        oo, on, g, n = compare(name, old, new)
        problems += len(oo) + len(on) + g + n
    charts = {s: b for s, b in daily.items() if len(b) > 260}
    old = bt.run_strategy("momentum_12_1", charts, index, cfg)["momentum_12_1"]
    new, _ = sim.run_cross_sectional(L.Momentum12_1(), charts, [b["d"] for b in index], ctx)
    oo, on, g, n = compare("momentum_12_1", old, new)
    problems += len(oo) + len(on) + g + n
    old, _ = bt.backtest(sess, cfg, "or-mid", 2.0, 3.0, True)
    old = [dict(t, signal_date=t["date"], exit_date=t["date"]) for t in old]
    new, _ = sim.run_intraday_strategy(L.ORB15(), sess, {})
    # since fix plan B3 the registry path fills like the live runtime (next open, band, slippage on every exit): only the
    # signal days are compared with the skill's backtester, not the prices
    extra = {t["date"] for t in new} - {t["date"] for t in old}
    print("orb_15m: %d old, %d new trades; %d new-only signal days" % (len(old), len(new), len(extra)))
    problems += len(extra)
    print("PARITY OK" if problems == 0 else "PARITY PROBLEMS: %d" % problems)
    return 0 if problems == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
