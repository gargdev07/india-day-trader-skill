#!/usr/bin/env python3
"""Backtester for trader-backtest: the pack's opening-range-breakout day trade,
replayed on real NSE 5-minute bars, with real costs. Standard library only.

    python3 backtest.py run                               # Nifty 50, last ~60 sessions, example config
    python3 backtest.py run --symbols RELIANCE,TCS,"M&M"  # or --universe trader/universe.txt --limit 100
    python3 backtest.py run --target-r 1 --stop or-low    # other exits
    python3 backtest.py run --capital 3000 --leverage 5   # size like a small MIS account
    python3 backtest.py run --all-signals                 # every signal, no portfolio limits
    python3 backtest.py show                              # the saved trader/backtest.json
    python3 backtest.py daily                             # the scanner's DAILY setups, 5 years, Nifty 50
    python3 backtest.py daily --hold swing --days 5       # hold up to 5 sessions as delivery (CNC)
    python3 backtest.py daily --hold day                  # buy the next open, out by the close (MIS)
    python3 backtest.py validate --setup oversold         # the go-live test -> trader/validation.json
    python3 backtest.py validate --setup rsi2_trend       # the pre-registered strategies (research/)

The rule, exactly as trader-entry, trader-exit and trader-risk run it live:
  - Opening range: the 9:15, 9:20 and 9:25 five-minute bars (15 minutes).
  - Entry: the first completed bar after the range that CLOSES above the range
    high, at that close; no entry after no_entries_after (15:00).
  - Stop: the range midpoint (or --stop or-low), rounded DOWN onto NSE's tick
    grid. Target: --target-r (2) times the risk, rounded onto the grid. A stop
    under 0.05% of the price is refused, as trader-exit refuses it.
  - Out at the stop, the target, or the close of the bar that ends at flat_by
    (15:15), whichever comes first. A bar that touches both counts as the stop.
    A bar that OPENS through the stop fills at its open (a gap), never better.
  - Slippage: --slip-bps (default 3 bps) against you on every fill.
  - Sizing: shares = the smallest of max_loss_per_trade_inr / risk a share and
    capital x leverage x max_position_pct / entry, whole shares. A trade too big
    for the account is skipped and counted.
  - Portfolio limits (unless --all-signals): at most max_trades_per_day entries a
    day, first come first served by entry time, and no new entry once the day's
    realised loss reaches max_daily_loss_inr.
  - Costs, per order (Zerodha intraday equity, check zerodha.com/charges):
    brokerage min(Rs 20, 0.03%); STT 0.025% on the sell; NSE transaction
    0.00297%; SEBI Rs 10 per crore; GST 18% on brokerage + transaction + SEBI;
    stamp duty 0.003% on the buy. Override with "costs" in the config.

Not in a backtest: news. A results day, a SEBI order or a block deal changes a
real day; trader-news --gate is a live filter and cannot be replayed from free
data. Yahoo keeps 5-minute bars for about 60 days, so a backtest covers about
60 sessions: a small sample. Say so with every result.

Data: Yahoo's chart endpoint (SYMBOL.NS, range=60d, interval=5m), one request
per symbol, cached in trader/cache/ for the day. The Nifty 50 list comes from
nsearchives.nseindia.com/content/indices/ind_nifty50list.csv. --offline DIR
reads <SYMBOL>.json(.gz) files instead.

Writes trader/backtest.json: the settings, the summary and every trade, which
trader-goal reads.

daily: the scanner's five daily setups (breakout_20d, bull_flag, reclaim_ma20,
oversold, oversold_bounce), found by trader-scanner's own find_setups on the same
63-close window its daily scan uses, over --years (5) of Yahoo daily bars.
  - A setup fires at a day's close; the trade buys the NEXT session's open.
  - --hold swing (default): stop --atr-stop (1.5) x ATR(14) under the entry, target
    --target-r (2) x the risk, out at the close of session --days (5) otherwise. A
    day that opens through the stop or the target fills at its open; a day that
    touches both counts as the stop. One trade per stock at a time. Delivery (CNC)
    costs: no brokerage, STT 0.1% each side, stamp 0.015% on the buy, NSE 0.00297%,
    SEBI, GST, and the Rs 15.34 DP charge per sell.
  - --hold day: the next session only, stop --atr-stop (0.5 for a day) x ATR, out at
    its close. Daily bars cannot say which of the stop or the target came first, so
    a day that touches both counts as the stop. Intraday (MIS) costs.
  - The baseline: the same entry and exits on EVERY stock and day, setup or not. A
    setup shows an edge only if it beats the baseline: years of rising large caps
    make almost any long look good on its own.
  - Results in R after costs, sized at max_loss_per_trade_inr with the position cap,
    per setup, per year, with a 90% range from resampling.
  Survivorship: today's Nifty 50, looked at over the past; the stocks that left the
  index are missing, which flatters every long.

validate: the go-live test for one daily setup (or the intraday breakout, --setup orb).
It runs the strategy on two separate groups of stocks (the Nifty 50 and the Nifty Next
50) and PASSES only if every one of these holds:
  - at least --min-trades (300) trades in all;
  - average R after costs above 0 on EACH group;
  - the lower end of the 90% resampled range of the combined average above 0;
  - average R after costs above 0 in the most recent 12 months;
  - beats the buy-anything baseline on each group.
It writes trader/validation.json. trader-risk refuses live orders ("paper": false)
unless a PASS from the last 30 days is there for the setup being traded, and at least
"min_paper_sessions" (20) sessions of dry-run tickets are in the broker log. A PASS is
evidence, not a promise: markets change.
"""

import argparse
import csv
import datetime
import gzip
import io
import json
import math
import os
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from decimal import Decimal, ROUND_FLOOR, ROUND_HALF_UP

if hasattr(sys.stdout, "reconfigure"):  # the rupee sign on a Windows console
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

UA = "Mozilla/5.0 (compatible; india-day-trader-skill/1.0)"
NIFTY50 = "https://nsearchives.nseindia.com/content/indices/ind_nifty50list.csv"
CHART = "https://%s.finance.yahoo.com/v8/finance/chart/%s?range=60d&interval=5m"
IST = datetime.timedelta(hours=5, minutes=30)
OPEN_MIN = 9 * 60 + 15
BAR = 5
SESSION_BARS = 75
PAUSE = 0.5
MIN_RISK_PCT = 0.05
DEFAULTS = {"budget": 100000, "max_position_pct": 75, "max_loss_per_trade_inr": 1000,
            "max_daily_loss_inr": 3000, "max_trades_per_day": 3, "no_entries_after": "15:00",
            "flat_by": "15:15"}
DELIVERY = {"brokerage_pct": 0.0, "brokerage_cap": 0.0, "stt_sell_pct": 0.1, "stt_buy_pct": 0.1,
            "txn_pct": 0.00297, "sebi_per_crore": 10.0, "gst_pct": 18.0, "stamp_buy_pct": 0.015,
            "dp_per_sell": 15.34}
SETUP_KEYS = ("breakout_20d", "bull_flag", "reclaim_ma20", "oversold", "oversold_bounce")
COSTS = {"brokerage_pct": 0.03, "brokerage_cap": 20.0, "stt_sell_pct": 0.025, "txn_pct": 0.00297,
         "sebi_per_crore": 10.0, "gst_pct": 18.0, "stamp_buy_pct": 0.003}
NSE_HOLIDAYS = {  # NSE circular 212/2025 (Dec 12, 2025) + CMTR 07/2026
    "2026-01-15", "2026-01-26", "2026-03-03", "2026-03-26", "2026-03-31", "2026-04-03", "2026-04-14",
    "2026-05-01", "2026-05-28", "2026-06-26", "2026-09-14", "2026-10-02", "2026-10-20", "2026-11-10",
    "2026-11-24", "2026-12-25",
}


def _core():
    """The shared india_quant core: installed (pip install -e .), or the repository this skill sits in.
    None when neither is there; the skill then keeps using its embedded copies."""
    for attempt in (0, 1):
        try:
            import india_quant.config  # noqa: F401
            import india_quant
            return india_quant
        except ImportError:
            root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            if attempt or not os.path.isfile(os.path.join(root, "india_quant", "__init__.py")):
                return None
            sys.path.insert(0, root)
    return None


def _core_holidays(embedded):
    """(holidays, years, source): from the core's config/calendar/nse.json when available, else the
    embedded table. A broken core config falls back loudly, never silently."""
    core = _core()
    if core is None:
        return embedded, None, "embedded"
    try:
        from india_quant import config as _cfg
        doc = _cfg.load("calendar/nse.json")
        hol = {}
        for y in doc["years"].values():
            hol.update(y["holidays"])
        return (set(hol) if isinstance(embedded, set) else hol), tuple(sorted(int(y) for y in doc["years"])), \
            "india_quant"
    except Exception as e:  # noqa: BLE001  the skill must keep working; the note says why
        print("note: india_quant calendar unreadable (%s); using this skill's embedded holiday list" % e,
              file=sys.stderr)
        return embedded, None, "embedded (core config unreadable)"


NSE_HOLIDAYS, _CORE_YEARS, HOLIDAY_SOURCE = _core_holidays(NSE_HOLIDAYS)
NOTE = ("A backtest of about 60 sessions is a small sample, without news, on free bars: "
        "it describes the past, it does not predict the next trade.")


class BTError(Exception):
    pass


# ---------------------------------------------------------------- prices, ticks, costs

TICK_BANDS = [(250, "0.01"), (1000, "0.05"), (5000, "0.10"), (10000, "0.50"), (20000, "1.00")]


def tick_size(price):
    for top, tick in TICK_BANDS:
        if price < top:
            return Decimal(tick)
    return Decimal("5.00")


def to_tick(x, tick, rounding):
    return float((Decimal(repr(x)) / tick).quantize(Decimal(1), rounding=rounding) * tick)


def order_costs(value, side, c=COSTS):
    """Rupees charged on one executed intraday order of `value` rupees."""
    brokerage = min(c["brokerage_cap"], value * c["brokerage_pct"] / 100)
    txn = value * c["txn_pct"] / 100
    sebi = value * c["sebi_per_crore"] / 1e7
    gst = (brokerage + txn + sebi) * c["gst_pct"] / 100
    stt = value * (c["stt_sell_pct"] if side == "sell" else c.get("stt_buy_pct", 0.0)) / 100
    dp = c.get("dp_per_sell", 0.0) if side == "sell" else 0.0
    stamp = value * c["stamp_buy_pct"] / 100 if side == "buy" else 0.0
    return brokerage + txn + sebi + gst + stt + stamp + dp


def _core_costs():
    """india_quant's effective-dated cost schedule, or None (then the embedded flat rates are used)."""
    if _core() is None:
        return None
    try:
        from india_quant import costs as _c
        _c.schedule()
        return _c
    except Exception as e:  # noqa: BLE001  keep working; say why
        print("note: india_quant cost schedule unreadable (%s); using embedded flat rates" % e, file=sys.stderr)
        return None


CORE_COSTS = _core_costs()
COST_SOURCE = "india_quant dated schedule (config/costs/zerodha_nse.json)" if CORE_COSTS else \
    "embedded flat rates (Nov 2026 cash; no dates)"


def _as_date(d):
    return d if isinstance(d, datetime.date) else datetime.date.fromisoformat(str(d)[:10])


def trade_costs(segment, buy_date, sell_date, buy_value, sell_value, override=None):
    """Rupees for one round trip. The core's dated schedule (rates in force on each order's date) when
    available; the embedded flat rates otherwise, or when the config overrides the rates."""
    if CORE_COSTS is not None and override is None:
        return CORE_COSTS.round_trip(segment, _as_date(buy_date), buy_value, sell_value, _as_date(sell_date))[0]
    c = override or (DELIVERY if segment == "cash_delivery" else COSTS)
    return order_costs(buy_value, "buy", c) + order_costs(sell_value, "sell", c)


def round_trip(entry, exit_, shares, c=COSTS):
    return order_costs(entry * shares, "buy", c) + order_costs(exit_ * shares, "sell", c)


# ---------------------------------------------------------------- data

def yahoo_symbol(sym):
    s = sym.upper()
    return s if s.startswith("^") or s.endswith((".NS", ".BO")) else s + ".NS"


def http_get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def nifty50(offline=None):
    if offline and os.path.isfile(os.path.join(offline, "ind_nifty50list.csv")):
        with open(os.path.join(offline, "ind_nifty50list.csv"), encoding="utf-8") as fh:
            text = fh.read()
    else:
        try:
            text = http_get(NIFTY50)
        except (urllib.error.URLError, OSError) as e:
            raise BTError("could not fetch the Nifty 50 list: %s (pass --symbols)" % getattr(e, "reason", e))
    rows = list(csv.DictReader(io.StringIO(text.lstrip("﻿"))))
    syms = [r["Symbol"].strip() for r in rows if r.get("Symbol")]
    if not syms:
        raise BTError("the Nifty 50 list is empty")
    return syms


def real_today():
    return (datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) + IST).date()


def asof_date(a):
    """--asof pins the data: the cache files of that day and the cutoff. Default: today (IST)."""
    d = datetime.date.fromisoformat(a.asof) if getattr(a, "asof", None) else real_today()
    if d > real_today():
        raise BTError("--asof %s is in the future" % d)
    return d


def _may_fetch(today):
    return today is None or today == real_today().isoformat()


def load_chart(sym, offline=None, cache=None, today=None):
    """-> raw Yahoo chart JSON text for 60 days of 5-minute bars."""
    if offline:
        for name in (sym + ".json", sym + ".json.gz"):
            p = os.path.join(offline, name)
            if os.path.isfile(p):
                if p.endswith(".gz"):
                    with gzip.open(p, "rt", encoding="utf-8") as fh:
                        return fh.read()
                with open(p, encoding="utf-8") as fh:
                    return fh.read()
        raise BTError("no offline file for %s" % sym)
    cpath = os.path.join(cache, "%s-%s-60d5m.json" % (sym.replace("&", "_"), today)) if cache else None
    if cpath and os.path.isfile(cpath):
        with open(cpath, encoding="utf-8") as fh:
            return fh.read()
    if not _may_fetch(today):
        raise BTError("no cached 5-minute data for %s as of %s (a past --asof only reads the cache)" % (sym, today))
    q = urllib.parse.quote(yahoo_symbol(sym), safe=".-")
    last = None
    for host in ("query2", "query1"):
        try:
            text = http_get(CHART % (host, q))
            break
        except urllib.error.HTTPError as e:
            last = "HTTP %d" % e.code
            if e.code == 429:
                time.sleep(5)
        except (urllib.error.URLError, OSError) as e:
            last = str(getattr(e, "reason", e))
    else:
        raise BTError("Yahoo: %s for %s" % (last, sym))
    if cpath:
        os.makedirs(cache, exist_ok=True)
        with open(cpath, "w", encoding="utf-8") as fh:
            fh.write(text)
    time.sleep(PAUSE)
    return text


def sessions(text, sym, before):
    """Yahoo chart JSON -> {date: [bar or None] * 75}, regular 5-minute bars in IST, days before `before`."""
    try:
        res = json.loads(text)["chart"]["result"][0]
    except (ValueError, KeyError, IndexError, TypeError):
        raise BTError("no usable chart for %s" % sym)
    q = ((res.get("indicators") or {}).get("quote") or [{}])[0]
    days = {}
    for i, ts in enumerate(res.get("timestamp") or []):
        o, h, l, c = (q.get(k, [None])[i] if i < len(q.get(k) or []) else None for k in ("open", "high", "low", "close"))
        if ts is None or ts % (BAR * 60) or None in (o, h, l, c):
            continue
        t = datetime.datetime(1970, 1, 1) + datetime.timedelta(seconds=int(ts)) + IST
        k = (t.hour * 60 + t.minute - OPEN_MIN) // BAR
        if not 0 <= k < SESSION_BARS or t.date() >= before:
            continue
        days.setdefault(t.date(), [None] * SESSION_BARS)[k] = {"o": o, "h": h, "l": l, "c": c,
                                                                "v": (q.get("volume") or [0] * (i + 1))[i] or 0}
    return days


def clock(k):
    """bar index -> the bar's CLOSE time, '9:45'."""
    m = OPEN_MIN + BAR * (k + 1)
    return "%d:%02d" % divmod(m, 60)


def bar_of(hhmm):
    """'15:15' -> the index of the bar that closes then."""
    h, m = map(int, hhmm.split(":"))
    return (h * 60 + m - OPEN_MIN) // BAR - 1


# ---------------------------------------------------------------- the rule on one day

def signal(day_bars, stop_rule="or-mid", target_r=2.0, or_bars=3, last_entry_bar=None, flat_bar=None,
           slip_bps=3.0):
    """One session -> the trade the rule would have made, or None. Prices only, no size."""
    if any(b is None for b in day_bars[:or_bars]):
        return None
    oh = max(b["h"] for b in day_bars[:or_bars])
    ol = min(b["l"] for b in day_bars[:or_bars])
    last_entry_bar = bar_of("15:00") if last_entry_bar is None else last_entry_bar
    flat_bar = bar_of("15:15") if flat_bar is None else flat_bar
    k = None
    for j in range(or_bars, min(last_entry_bar, SESSION_BARS - 1) + 1):
        b = day_bars[j]
        if b is not None and b["c"] > oh:
            k = j
            break
    if k is None:
        return None
    slip = slip_bps / 1e4
    signal_px = day_bars[k]["c"]
    entry = signal_px * (1 + slip)
    tick = tick_size(signal_px)
    raw_stop = (oh + ol) / 2 if stop_rule == "or-mid" else ol
    stop = to_tick(raw_stop, tick, ROUND_FLOOR)
    risk = entry - stop
    if risk <= 0 or risk < entry * MIN_RISK_PCT / 100:
        return {"skipped": "stop too tight", "entry_bar": k}
    target = to_tick(signal_px + target_r * (signal_px - stop), tick, ROUND_HALF_UP)
    exit_px, why, xk = None, None, None
    for j in range(k + 1, flat_bar + 1):
        b = day_bars[j]
        if b is None:
            continue  # no trade in that bar: nothing could fill
        if b["o"] <= stop:
            exit_px, why, xk = b["o"], "stop (gap)", j
        elif b["l"] <= stop:
            exit_px, why, xk = stop, "stop", j
        elif b["o"] >= target:
            exit_px, why, xk = b["o"], "target (gap)", j
        elif b["h"] >= target:
            exit_px, why, xk = target, "target", j
        if why:
            break
    if why is None:
        xk = flat_bar
        while xk > k and day_bars[xk] is None:
            xk -= 1
        if xk <= k:
            return None
        exit_px, why = day_bars[xk]["c"], "flat by close"
    exit_px = exit_px * (1 - slip)
    return {"entry_bar": k, "entry_time": clock(k), "entry": round(entry, 2), "signal": signal_px,
            "or_high": oh, "or_low": ol, "stop": stop, "target": target, "risk": round(risk, 4),
            "exit": round(exit_px, 2), "exit_time": clock(xk), "exit_why": why,
            "r": round((exit_px - entry) / risk, 4)}


def size_trade(t, capital, leverage, pos_pct, max_loss):
    """Whole shares under the max loss and the position cap; 0 if none fit."""
    by_loss = int(max_loss // t["risk"]) if t["risk"] > 0 else 0
    by_cap = int(capital * leverage * pos_pct / 100 // t["entry"])
    return max(0, min(by_loss, by_cap))


# ---------------------------------------------------------------- the run

def backtest(charts, cfg, stop_rule="or-mid", target_r=2.0, slip_bps=3.0, all_signals=False,
             capital=None, leverage=1.0, costs=COSTS):
    """charts = {SYM: {date: bars}} -> (trades, stats). Portfolio rules unless all_signals."""
    capital = float(capital if capital is not None else cfg["budget"])
    last_entry_bar, flat_bar = bar_of(cfg["no_entries_after"]), bar_of(cfg["flat_by"])
    per_day, skipped = {}, {"stop too tight": 0, "too big for the account": 0}
    for sym, days in charts.items():
        for d, bars in days.items():
            s = signal(bars, stop_rule, target_r, 3, last_entry_bar, flat_bar, slip_bps)
            if not s:
                continue
            if "skipped" in s:
                skipped[s["skipped"]] += 1
                continue
            per_day.setdefault(d, []).append(dict(s, symbol=sym, date=d.isoformat()))
    trades, equity = [], capital
    for d in sorted(per_day):
        todays = sorted(per_day[d], key=lambda t: (t["entry_bar"], t["symbol"]))
        taken, day_risk = 0, 0.0
        for t in todays:
            shares = size_trade(t, capital, leverage, cfg["max_position_pct"], cfg["max_loss_per_trade_inr"])
            if shares <= 0:
                skipped["too big for the account"] += 1
                continue
            # trader-risk's day limits: entries a day, and the max losses at the stops of today's entries
            if not all_signals and (taken >= cfg["max_trades_per_day"] or
                                    day_risk + shares * t["risk"] > cfg["max_daily_loss_inr"] + 1e-9):
                continue
            gross = (t["exit"] - t["entry"]) * shares
            cost = trade_costs("cash_intraday", d, d, t["entry"] * shares, t["exit"] * shares,
                               None if costs is COSTS else costs)
            net = gross - cost
            t.update(shares=shares, gross=round(gross, 2), costs=round(cost, 2), net=round(net, 2),
                     r_net=round(net / (t["risk"] * shares), 4))
            trades.append(t)
            taken += 1
            day_risk += shares * t["risk"]
            equity += net
    return trades, summarise(trades, capital, skipped, len({d for s in charts.values() for d in s}))


def summarise(trades, capital, skipped, n_sessions):
    if not trades:
        return {"trades": 0, "sessions": n_sessions, "skipped": skipped}
    wins = [t for t in trades if t["net"] > 0]
    gross_win = sum(t["net"] for t in wins)
    gross_loss = -sum(t["net"] for t in trades if t["net"] <= 0)
    eq, peak, dd = capital, capital, 0.0
    for t in trades:
        eq += t["net"]
        peak = max(peak, eq)
        dd = max(dd, peak - eq)
    by_why = {}
    for t in trades:
        w = t["exit_why"].split(" (")[0]
        by_why[w] = by_why.get(w, 0) + 1
    n = len(trades)
    return {"trades": n, "sessions": n_sessions, "skipped": skipped, "by_exit": by_why,
            "win_rate": round(len(wins) / n * 100, 1),
            "avg_r_gross": round(sum(t["r"] for t in trades) / n, 3),
            "avg_r_net": round(sum(t["r_net"] for t in trades) / n, 3),
            "pnl_gross": round(sum(t["gross"] for t in trades), 2),
            "costs": round(sum(t["costs"] for t in trades), 2),
            "pnl_net": round(sum(t["net"] for t in trades), 2),
            "profit_factor": round(gross_win / gross_loss, 2) if gross_loss else None,
            "max_drawdown": round(dd, 2), "end_equity": round(capital + sum(t["net"] for t in trades), 2),
            "first_day": trades[0]["date"], "last_day": trades[-1]["date"]}


def by_symbol(trades):
    out = {}
    for t in trades:
        s = out.setdefault(t["symbol"], {"symbol": t["symbol"], "trades": 0, "net": 0.0, "r_net": 0.0})
        s["trades"] += 1
        s["net"] += t["net"]
        s["r_net"] += t["r_net"]
    for s in out.values():
        s["net"] = round(s["net"], 2)
        s["avg_r_net"] = round(s.pop("r_net") / s["trades"], 3)
    return sorted(out.values(), key=lambda s: -s["net"])


def bootstrap_avg_r(trades, n=2000, seed=19):
    """A 90% range for the average net R from resampling the trades: how much the sample can tell."""
    if len(trades) < 10:
        return None
    rng = random.Random(seed)
    rs = [t["r_net"] for t in trades]
    means = sorted(sum(rng.choice(rs) for _ in rs) / len(rs) for _ in range(n))
    return round(means[int(0.05 * n)], 3), round(means[int(0.95 * n)], 3)


# ---------------------------------------------------------------- daily setups

def load_scanner():
    """trader-scanner's scan.py, so the setups are exactly the ones the scanner flags."""
    import importlib.util
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "trader-scanner", "scan.py")
    if not os.path.isfile(path):
        raise BTError("trader-scanner/scan.py is not next to this skill; the daily mode uses its setups")
    spec = importlib.util.spec_from_file_location("trader_scan_for_backtest", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def daily_bars(text, sym):
    """Yahoo daily chart JSON -> [{"d", "o", "h", "l", "c", "v"}] oldest first, complete bars only."""
    try:
        res = json.loads(text)["chart"]["result"][0]
    except (ValueError, KeyError, IndexError, TypeError):
        raise BTError("no usable daily chart for %s" % sym)
    q = ((res.get("indicators") or {}).get("quote") or [{}])[0]
    out = {}
    for i, ts in enumerate(res.get("timestamp") or []):
        row = [(q.get(k) or [None] * (i + 1))[i] if i < len(q.get(k) or []) else None
               for k in ("open", "high", "low", "close", "volume")]
        if ts is None or None in row[:4]:
            continue
        d = (datetime.datetime(1970, 1, 1) + datetime.timedelta(seconds=int(ts)) + IST).date()
        out[d] = {"d": d, "o": row[0], "h": row[1], "l": row[2], "c": row[3], "v": row[4] or 0}
    return [out[d] for d in sorted(out)]


def atr(bars, i, n=14):
    """Wilder-free simple ATR of the n bars ending at i (true range)."""
    if i < n:
        return None
    trs = [max(bars[j]["h"] - bars[j]["l"], abs(bars[j]["h"] - bars[j - 1]["c"]),
               abs(bars[j]["l"] - bars[j - 1]["c"])) for j in range(i - n + 1, i + 1)]
    return sum(trs) / n


def daily_trade(bars, i, hold="swing", days=5, atr_stop=1.5, target_r=2.0, slip_bps=3.0):
    """A setup at bar i's close -> the trade from bar i+1's open, or None."""
    a = atr(bars, i)
    if a is None or i + 1 >= len(bars):
        return None
    slip = slip_bps / 1e4
    first = bars[i + 1]
    entry = first["o"] * (1 + slip)
    tick = tick_size(first["o"])
    stop = to_tick(first["o"] - atr_stop * a, tick, ROUND_FLOOR)
    risk = entry - stop
    if risk <= 0:
        return None
    target = to_tick(first["o"] + target_r * (first["o"] - stop), tick, ROUND_HALF_UP)
    last = i + 1 if hold == "day" else min(i + days, len(bars) - 1)
    if hold != "day" and i + days > len(bars) - 1:
        return None  # not enough future bars to finish the trade
    exit_px, why, xi = None, None, None
    for j in range(i + 1, last + 1):
        b = bars[j]
        o = b["o"] if j > i + 1 else entry  # the first day starts at the entry
        if o <= stop:
            exit_px, why = b["o"], "stop (gap)"
        elif b["l"] <= stop:
            exit_px, why = stop, "stop"
        elif o >= target:
            exit_px, why = b["o"], "target (gap)"
        elif b["h"] >= target:
            exit_px, why = target, "target"
        if why:
            xi = j
            break
    if why is None:
        xi, exit_px, why = last, bars[last]["c"], "time" if hold != "day" else "close"
    exit_px *= (1 - slip)
    return {"entry_date": first["d"].isoformat(), "exit_date": bars[xi]["d"].isoformat(), "exit_index": xi,
            "entry": round(entry, 2), "stop": stop, "target": target, "risk": round(risk, 4),
            "exit": round(exit_px, 2), "exit_why": why, "r": round((exit_px - entry) / risk, 4)}


def r_net(t, cfg, costs):
    """Net R of a trade sized like the pack sizes it (whole shares, max loss, position cap)."""
    shares = size_trade(t, cfg["budget"], 1.0, cfg["max_position_pct"], cfg["max_loss_per_trade_inr"])
    if shares <= 0:
        return None, 0
    gross = (t["exit"] - t["entry"]) * shares
    segment = "cash_delivery" if costs is DELIVERY else "cash_intraday"
    cost = trade_costs(segment, t["entry_date"], t["exit_date"], t["entry"] * shares, t["exit"] * shares,
                       None if costs in (DELIVERY, COSTS) else costs)
    return (gross - cost) / (t["risk"] * shares), shares


def daily_backtest(charts, scan, cfg, hold="swing", days=5, atr_stop=1.5, target_r=2.0, slip_bps=3.0,
                   window=63, min_price=50.0, baseline_every=1):
    """charts = {SYM: [daily bars]} -> {group: [trades]} for each setup and "baseline"."""
    costs = DELIVERY if hold != "day" else COSTS
    groups = {k: [] for k in SETUP_KEYS + ("baseline",)}
    for sym, bars in charts.items():
        closes = [b["c"] for b in bars]
        busy = {k: -1 for k in groups}      # one trade per stock at a time, per group
        for i in range(max(window, 15), len(bars) - 1):
            if bars[i]["c"] < min_price:
                continue
            tags, _ = scan.find_setups(closes[i - window + 1:i + 1])
            fire = list(tags) + (["baseline"] if i % baseline_every == 0 else [])
            for k in fire:
                if k not in groups or i < busy[k]:
                    continue
                t = daily_trade(bars, i, hold, days, atr_stop, target_r, slip_bps)
                if not t:
                    continue
                rn, shares = r_net(t, cfg, costs)
                if rn is None:
                    continue
                t.update(symbol=sym, setup=k, signal_date=bars[i]["d"].isoformat(), shares=shares,
                         r_net=round(rn, 4))
                groups[k].append(t)
                busy[k] = t["exit_index"] + 1
    return groups


def group_stats(trades, seed=19):
    if not trades:
        return {"trades": 0}
    n = len(trades)
    rs = [t["r_net"] for t in trades]
    by_year = {}
    for t in trades:
        y = t["entry_date"][:4]
        by_year.setdefault(y, []).append(t["r_net"])
    rng = random.Random(seed)
    means = sorted(sum(rng.choice(rs) for _ in rs) / n for _ in range(1000)) if n >= 10 else None
    return {"trades": n, "win_rate": round(sum(1 for r in rs if r > 0) / n * 100, 1),
            "avg_r_gross": round(sum(t["r"] for t in trades) / n, 3), "avg_r_net": round(sum(rs) / n, 3),
            "total_r_net": round(sum(rs), 1),
            "range90": [round(means[50], 3), round(means[950], 3)] if means else None,
            "by_year": {y: [len(v), round(sum(v) / len(v), 3)] for y, v in sorted(by_year.items())}}


def render_daily(doc):
    a, g = doc["settings"], doc["groups"]
    base = g["baseline"].get("avg_r_net")
    out = ["Daily-setup backtest: %d NSE symbols, %s to %s, Yahoo daily bars, %s."
           % (len(a["symbols"]), a["first"], a["last"],
              "next-day trade, stop %g ATR, %gR target, out at the close, intraday costs"
              % (a["atr_stop"], a["target_r"]) if a["hold"] == "day" else
              "swing up to %d sessions from the next open, stop %g ATR, %gR target, delivery costs"
              % (a["days"], a["atr_stop"], a["target_r"])),
           "Setups from trader-scanner's find_setups on a %d-close window; one trade per stock at a time." % a["window"],
           "",
           "  %-16s %7s %7s %10s %10s %18s  %s" % ("setup", "trades", "win %", "avg R", "avg R net",
                                                  "90% range (net)", "vs baseline")]
    for k in SETUP_KEYS + ("baseline",):
        s = g[k]
        if not s.get("trades"):
            out.append("  %-16s %7d" % (k, 0))
            continue
        rng = "%+.3f to %+.3f" % tuple(s["range90"]) if s.get("range90") else "-"
        diff = "" if k == "baseline" or base is None else "%+.3f" % (s["avg_r_net"] - base)
        out.append("  %-16s %7d %7.1f %+10.3f %+10.3f %18s  %s" % (k, s["trades"], s["win_rate"], s["avg_r_gross"],
                                                                 s["avg_r_net"], rng, diff))
    out += ["", "By year (trades, avg R net):"]
    years = sorted({y for k in g for y in (g[k].get("by_year") or {})})
    out.append("  %-16s " % "" + " ".join("%13s" % y for y in years))
    for k in SETUP_KEYS + ("baseline",):
        by = g[k].get("by_year") or {}
        out.append("  %-16s " % k + " ".join("%13s" % ("%d %+.2f" % tuple(by[y]) if y in by else "-") for y in years))
    out += ["", "A setup shows an edge only if its net R beats the baseline's, in most years, with a range "
            "that clears it. Survivorship (today's Nifty 50) flatters every long here.", NOTE.replace(
                "A backtest of about 60 sessions is a small sample, without news, on free bars", "Free daily bars, no news")]
    return "\n".join(out)


_NSE = {}


def nse_daily(root):
    """NSE's official EQ series, split/bonus-adjusted by india_quant's data layer
    (processed/cash_eq_adjusted.parquet). -> ({symbol: [bars]}, {symbol: set of suspect dates})."""
    if root not in _NSE:
        path = os.path.join(root, "processed", "cash_eq_adjusted.parquet")
        if not os.path.isfile(path):
            raise BTError("no %s: build it with python -m india_quant.data all --root %s" % (path, root))
        try:
            import pyarrow.parquet as pq
        except ImportError:
            raise BTError("--source nse reads Parquet: pip install pyarrow")
        cols = ["date", "symbol", "open", "high", "low", "close", "volume", "suspect_jump"]
        bars, suspect = {}, {}
        for r in pq.read_table(path, columns=cols).to_pylist():
            bars.setdefault(r["symbol"], []).append({"d": r["date"], "o": r["open"], "h": r["high"], "l": r["low"],
                                                     "c": r["close"], "v": r["volume"] or 0})
            if r["suspect_jump"]:
                suspect.setdefault(r["symbol"], set()).add(r["date"])
        for v in bars.values():
            v.sort(key=lambda b: b["d"])
        _NSE[root] = (bars, suspect)
    return _NSE[root]


def get_daily(sym, a, today):
    """Daily bars before `today` from the chosen source: Yahoo (cached per day) or NSE's official data."""
    if getattr(a, "source", "yahoo") == "nse":
        bars, _ = nse_daily(a.data_root)
        if sym not in bars:
            raise BTError("%s is not in the NSE EQ data" % sym)
        start = today - datetime.timedelta(days=int(365.25 * a.years))
        return [b for b in bars[sym] if start <= b["d"] < today]
    return [b for b in daily_bars(load_daily(sym, a.years, a.offline, a.cache, today.isoformat()), sym)
            if b["d"] < today]


def drop_suspect(groups, charts, suspect, lookback):
    """Remove trades whose look-back window or holding period touches a suspect (unconfirmed) price
    jump: an unadjusted split there would be a false move. -> {group: trades removed}."""
    if not suspect:
        return {}
    idx = {s: {b["d"]: i for i, b in enumerate(bars)} for s, bars in charts.items() if s in suspect}
    bad = {s: sorted(idx[s][d] for d in suspect[s] if d in idx[s]) for s in idx}
    removed = {}
    for g, trades in groups.items():
        keep = []
        for t in trades:
            s_ = t["symbol"]
            if s_ in bad and bad[s_]:
                i = idx[s_][_as_date(t["signal_date"])]
                if any(i - lookback <= k <= t["exit_index"] for k in bad[s_]):
                    removed[g] = removed.get(g, 0) + 1
                    continue
            keep.append(t)
        groups[g] = keep
    return removed


def cmd_daily(a):
    cfg = read_cfg(a.config)
    scan = load_scanner()
    syms = [s.strip().upper() for s in a.symbols.split(",")] if a.symbols else nifty50(a.offline)
    if a.limit:
        syms = syms[:a.limit]
    today = asof_date(a)
    charts, failed = {}, {}
    for i, sym in enumerate(syms):
        if not a.offline and not a.quiet and i and i % 10 == 0:
            print("  fetched %d of %d charts..." % (i, len(syms)), file=sys.stderr)
        try:
            bars = get_daily(sym, a, today)
        except BTError as e:
            failed[sym] = str(e)
            continue
        if len(bars) > a.window + 20:
            charts[sym] = bars
    if not charts:
        raise BTError("no daily charts: " + "; ".join("%s %s" % kv for kv in list(failed.items())[:3]))
    atr_stop = a.atr_stop if a.atr_stop is not None else (0.5 if a.hold == "day" else 1.5)
    groups = daily_backtest(charts, scan, cfg, a.hold, a.days, atr_stop, a.target_r, a.slip_bps, a.window)
    removed = drop_suspect(groups, charts, nse_daily(a.data_root)[1] if a.source == "nse" else {}, a.window)
    doc = {"created_by": "trader-backtest daily",
           "settings": {"source": a.source, "suspect_trades_removed": removed, "cost_source": COST_SOURCE,
                        "symbols": sorted(charts), "failed": failed, "hold": a.hold, "days": a.days,
                        "atr_stop": atr_stop, "target_r": a.target_r, "slip_bps": a.slip_bps, "window": a.window,
                        "years": a.years, "first": min(b[0]["d"] for b in charts.values()).isoformat(),
                        "last": max(b[-1]["d"] for b in charts.values()).isoformat(),
                        "sizing": {"budget": cfg["budget"], "max_loss_per_trade_inr": cfg["max_loss_per_trade_inr"],
                                   "max_position_pct": cfg["max_position_pct"]}},
           "groups": {k: group_stats(v) for k, v in groups.items()}}
    if not a.no_write:
        d = os.path.dirname(a.out)
        if d:
            os.makedirs(d, exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as fh:
            json.dump(dict(doc, trades={k: v for k, v in groups.items() if k != "baseline"}), fh, indent=1)
            fh.write("\n")
    print(json.dumps(doc, indent=2) if a.json else render_daily(doc))
    return 0


NIFTY_NEXT50 = "https://nsearchives.nseindia.com/content/indices/ind_niftynext50list.csv"


# ---------------------------------------------------------------- pre-registered strategies
# research/PREREGISTRATION.md fixes these rules and settings; do not tune them after a result.

STRATEGIES = ("rsi2_trend", "momentum_12_1", "high52_trend")


def sma_series(vals, n):
    out, run = [None] * len(vals), 0.0
    for i, v in enumerate(vals):
        run += v
        if i >= n:
            run -= vals[i - n]
        if i >= n - 1:
            out[i] = run / n
    return out


def rsi_series(closes, n):
    """Wilder's RSI for every bar (None until n changes are in)."""
    out = [None] * len(closes)
    if len(closes) <= n:
        return out
    g = [max(0.0, closes[i] - closes[i - 1]) for i in range(1, len(closes))]
    lo = [max(0.0, closes[i - 1] - closes[i]) for i in range(1, len(closes))]
    ag, al = sum(g[:n]) / n, sum(lo[:n]) / n
    out[n] = 100 - 100 / (1 + ag / al) if al else 100.0
    for i in range(n, len(g)):
        ag = (ag * (n - 1) + g[i]) / n
        al = (al * (n - 1) + lo[i]) / n
        out[i + 1] = 100 - 100 / (1 + ag / al) if al else 100.0
    return out


def atr_series(bars, n=14):
    tr = [None] + [max(bars[j]["h"] - bars[j]["l"], abs(bars[j]["h"] - bars[j - 1]["c"]),
                       abs(bars[j]["l"] - bars[j - 1]["c"])) for j in range(1, len(bars))]
    out = [None] * len(bars)
    for i in range(n, len(bars)):
        out[i] = sum(tr[i - n + 1:i + 1]) / n
    return out


def market_filter(index_bars):
    """{date: True when the Nifty 50 closed above its 200-day average}."""
    closes = [b["c"] for b in index_bars]
    ma = sma_series(closes, 200)
    return {b["d"]: (ma[i] is not None and b["c"] > ma[i]) for i, b in enumerate(index_bars)}


def run_trade(bars, i_sig, stop_dist, max_days=10 ** 6, exit_fn=None, hard_exit=None, slip_bps=3.0):
    """Buy bars[i_sig + 1]'s open; out at the stop, at the open after exit_fn(j) turns true at j's
    close, at the open of bar `hard_exit`, or at the close of the max_days-th session. None if the
    data ends first (an unfinished trade is not counted)."""
    e = i_sig + 1
    if e >= len(bars) or stop_dist is None or stop_dist <= 0:
        return None
    slip = slip_bps / 1e4
    o0 = bars[e]["o"]
    entry = o0 * (1 + slip)
    stop = to_tick(o0 - stop_dist, tick_size(o0), ROUND_FLOOR)
    risk = entry - stop
    if risk <= 0:
        return None
    exit_px = why = xi = None
    j = e
    while j < len(bars):
        b = bars[j]
        o = b["o"] if j > e else entry
        if hard_exit is not None and j == hard_exit and j > e:
            exit_px, why, xi = b["o"], "rebalance", j
            break
        if o <= stop:
            exit_px, why, xi = b["o"], "stop (gap)", j
            break
        if b["l"] <= stop:
            exit_px, why, xi = stop, "stop", j
            break
        if exit_fn is not None and exit_fn(j):
            if j + 1 >= len(bars):
                return None
            exit_px, why, xi = bars[j + 1]["o"], "exit signal", j + 1
            break
        if j - e + 1 >= max_days:
            exit_px, why, xi = b["c"], "time", j
            break
        j += 1
    if why is None:
        return None
    exit_px *= (1 - slip)
    return {"entry_date": bars[e]["d"].isoformat(), "exit_date": bars[xi]["d"].isoformat(), "exit_index": xi,
            "entry": round(entry, 2), "stop": stop, "risk": round(risk, 4), "exit": round(exit_px, 2),
            "exit_why": why, "r": round((exit_px - entry) / risk, 4)}


def _finish(t, sym, name, i, bars, cfg):
    rn, shares = r_net(t, cfg, DELIVERY)
    if rn is None:
        return None
    t.update(symbol=sym, setup=name, signal_date=bars[i]["d"].isoformat(), shares=shares, r_net=round(rn, 4))
    return t


def per_stock_strategy(name, charts, mkt, cfg):
    """rsi2_trend and high52_trend: signals stock by stock, one trade at a time per group."""
    groups = {name: [], "baseline": []}
    for sym, bars in charts.items():
        c = [b["c"] for b in bars]
        ma200, atr = sma_series(c, 200), atr_series(bars, 14)
        if name == "rsi2_trend":
            ma5, r2 = sma_series(c, 5), rsi_series(c, 2)
            k_stop, max_days = 2.5, 10
            exit_fn = lambda j, c=c, ma5=ma5: ma5[j] is not None and c[j] > ma5[j]
            fires = lambda i: r2[i] is not None and r2[i] < 10
        else:
            ma20 = sma_series(c, 20)
            k_stop, max_days = 3.0, 40
            exit_fn = lambda j, c=c, ma20=ma20: ma20[j] is not None and c[j] < ma20[j]
            fires = lambda i, c=c: i >= 251 and c[i] >= max(c[i - 251:i])
        busy = {name: -1, "baseline": -1}
        for i in range(200, len(bars) - 1):
            if ma200[i] is None or c[i] <= ma200[i] or not mkt.get(bars[i]["d"]) or atr[i] is None:
                continue
            for g in ([name] if fires(i) else []) + ["baseline"]:
                if i < busy[g]:
                    continue
                t = run_trade(bars, i, k_stop * atr[i], max_days, exit_fn)
                if t and _finish(t, sym, g if g == "baseline" else name, i, bars, cfg):
                    groups[g].append(t)
                    busy[g] = t["exit_index"] + 1
    return groups


def momentum_strategy(charts, mkt, index_bars, cfg, top=10):
    """momentum_12_1: monthly, the top 10 by the return from 252 to 21 sessions ago, above their 200-day."""
    name = "momentum_12_1"
    groups = {name: [], "baseline": []}
    firsts, seen = [], set()
    for b in index_bars:
        key = (b["d"].year, b["d"].month)
        if key not in seen:
            seen.add(key)
            firsts.append(b["d"])
    idx = {sym: {b["d"]: i for i, b in enumerate(bars)} for sym, bars in charts.items()}
    pre = {}
    for sym, bars in charts.items():
        c = [b["c"] for b in bars]
        pre[sym] = (c, sma_series(c, 200), atr_series(bars, 14))
    for k, d in enumerate(firsts[:-1]):
        if not mkt.get(d):
            continue
        nxt = firsts[k + 1]
        ranked = []
        for sym, bars in charts.items():
            i = idx[sym].get(d)
            c, ma200, atr = pre[sym]
            if i is None or i < 252 or ma200[i] is None or atr[i] is None or c[i] <= ma200[i]:
                continue
            ranked.append((c[i - 21] / c[i - 252] - 1, sym, i))
        ranked.sort(reverse=True)
        for rank, (_, sym, i) in enumerate(ranked):
            bars = charts[sym]
            hard = idx[sym].get(nxt)
            if hard is None:
                continue
            for g in ([name] if rank < top else []) + ["baseline"]:
                t = run_trade(bars, i, 3.0 * pre[sym][2][i], hard_exit=hard)
                if t and _finish(t, sym, g if g == "baseline" else name, i, bars, cfg):
                    groups[g].append(t)
    return groups


def run_strategy(name, charts, index_bars, cfg):
    mkt = market_filter(index_bars)
    if name == "momentum_12_1":
        return momentum_strategy(charts, mkt, index_bars, cfg)
    return per_stock_strategy(name, charts, mkt, cfg)


def index_list(url, name, offline=None):
    p = os.path.join(offline, name) if offline else None
    if p and os.path.isfile(p):
        with open(p, encoding="utf-8") as fh:
            text = fh.read()
    else:
        try:
            text = http_get(url)
        except (urllib.error.URLError, OSError) as e:
            raise BTError("could not fetch %s: %s" % (name, getattr(e, "reason", e)))
    return [r["Symbol"].strip() for r in csv.DictReader(io.StringIO(text.lstrip("\ufeff"))) if r.get("Symbol")]


def judge(groups_by_universe, setup, min_trades=300, last_year_from=None):
    """{universe: {setup: [trades], "baseline": [trades]}} -> (passed, checks, numbers)."""
    checks, nums = [], {}
    allt = []
    for u, g in groups_by_universe.items():
        mine, base = g.get(setup) or [], g.get("baseline") or []
        st, bs = group_stats(mine), group_stats(base)
        nums[u] = {"trades": st.get("trades", 0), "avg_r_net": st.get("avg_r_net"),
                   "baseline_avg_r_net": bs.get("avg_r_net")}
        allt += mine
        ok = st.get("trades") and st["avg_r_net"] > 0
        checks.append(("average R after costs above 0 on %s (%s)" % (u, "%+.3f" % st["avg_r_net"]
                                                                    if st.get("trades") else "no trades"), bool(ok)))
        if base:
            ok = st.get("trades") and bs.get("trades") and st["avg_r_net"] > bs["avg_r_net"]
            checks.append(("beats the baseline on %s" % u, bool(ok)))
    n = len(allt)
    checks.insert(0, ("at least %d trades (%d)" % (min_trades, n), n >= min_trades))
    comb = group_stats(allt)
    lo = comb["range90"][0] if comb.get("range90") else None
    checks.append(("90%% range of the average clears 0 (lower end %s)" % ("%+.3f" % lo if lo is not None else "-"),
                   lo is not None and lo > 0))
    if last_year_from:
        recent = [t["r_net"] for t in allt if (t.get("entry_date") or t.get("date", "")) >= last_year_from]
        avg = sum(recent) / len(recent) if recent else None
        checks.append(("last 12 months above 0 (%s, %d trades)" % ("%+.3f" % avg if avg is not None else "-",
                                                                   len(recent)), avg is not None and avg > 0))
        nums["last_12_months"] = {"trades": len(recent), "avg_r_net": avg}
    nums["combined"] = {"trades": n, "avg_r_net": comb.get("avg_r_net"), "range90": comb.get("range90")}
    return all(ok for _, ok in checks), checks, nums


def cmd_validate(a):
    cfg = read_cfg(a.config)
    today = asof_date(a)
    universes = {"Nifty 50": nifty50(a.offline), "Nifty Next 50": index_list(NIFTY_NEXT50, "ind_niftynext50list.csv",
                                                                             a.offline)}
    by_u, removed = {}, {}
    if a.setup == "orb":
        if a.source == "nse":
            raise BTError("the intraday ORB needs 5-minute bars; NSE's bhavcopies are end of day: use --source yahoo")
        for u, syms in universes.items():
            charts = {}
            for s_ in syms:
                try:
                    charts[s_] = {d: b for d, b in sessions(load_chart(s_, a.offline, a.cache, today.isoformat()), s_,
                                                            today + datetime.timedelta(days=1)).items()
                                  if d.weekday() < 5 and d.isoformat() not in NSE_HOLIDAYS}
                except BTError:
                    continue
            trades, _ = backtest(charts, cfg, "or-mid", a.target_r, 3.0, True)
            by_u[u] = {"orb": [dict(t, entry_date=t["date"]) for t in trades], "baseline": []}  # judged against 0
    elif a.setup in STRATEGIES:
        index_bars = [b for b in daily_bars(load_daily("^NSEI", a.years, a.offline, a.cache, today.isoformat()),
                                            "^NSEI") if b["d"] < today]
        for u, syms in universes.items():
            charts = {}
            for s_ in syms:
                try:
                    bars = get_daily(s_, a, today)
                except BTError:
                    continue
                if len(bars) > 260:
                    charts[s_] = bars
            by_u[u] = run_strategy(a.setup, charts, index_bars, cfg)
            if a.source == "nse":
                removed[u] = drop_suspect(by_u[u], charts, nse_daily(a.data_root)[1], 252)
    else:
        if a.setup not in SETUP_KEYS:
            raise BTError("--setup is one of %s, %s, or orb" % (", ".join(SETUP_KEYS), ", ".join(STRATEGIES)))
        scan = load_scanner()
        for u, syms in universes.items():
            charts = {}
            for s_ in syms:
                try:
                    bars = get_daily(s_, a, today)
                except BTError:
                    continue
                if len(bars) > 83:
                    charts[s_] = bars
            atr_stop = a.atr_stop if a.atr_stop is not None else 1.5
            by_u[u] = daily_backtest(charts, scan, cfg, "swing", a.days, atr_stop, a.target_r, 3.0)
            if a.source == "nse":
                removed[u] = drop_suspect(by_u[u], charts, nse_daily(a.data_root)[1], 63)
    year_ago = (today - datetime.timedelta(days=365)).isoformat()
    passed, checks, nums = judge(by_u, a.setup, a.min_trades, year_ago)
    for u, g in by_u.items():  # the year-by-year picture, for the report
        st = group_stats(g.get(a.setup) or [])
        nums[u]["by_year"] = st.get("by_year")
        nums[u]["win_rate"] = st.get("win_rate")
    doc = {"created_by": "trader-backtest validate", "date": today.isoformat(), "setup": a.setup,
           "source": a.source, "suspect_trades_removed": removed, "cost_source": COST_SOURCE,
           "params": {"days": a.days, "atr_stop": a.atr_stop, "target_r": a.target_r, "years": a.years},
           "passed": passed, "checks": [{"check": c, "ok": ok} for c, ok in checks], "numbers": nums}
    if not a.no_write:
        d = os.path.dirname(a.out)
        if d:
            os.makedirs(d, exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as fh:
            json.dump(doc, fh, indent=2)
            fh.write("\n")
    if a.json:
        print(json.dumps(doc, indent=2))
    else:
        print("Go-live test for %s (%s):" % (a.setup, "PASSED" if passed else "FAILED"))
        for c, ok in checks:
            print("  [%s] %s" % ("x" if ok else " ", c))
        for u in by_u:
            by = nums[u].get("by_year") or {}
            print("  %s by year (trades, avg R net): %s" % (u, ", ".join("%s %d %+.2f" % (y, v[0], v[1])
                                                                      for y, v in sorted(by.items()))))
        print("PASSED: trader-risk may allow live orders for %s, after %s dry-run sessions." % (
            a.setup, cfg.get("min_paper_sessions", 20)) if passed else
            "FAILED: trader-risk keeps refusing live orders. Keep it in dry run; the evidence is not there.")
        print("A pass is evidence from the past, not a promise. Re-run it monthly; it expires after 30 days.")
    return 0 if passed else 1


def load_daily(sym, years, offline=None, cache=None, today=None):
    if offline:
        for name in (sym + "-1d.json", sym + "-1d.json.gz"):
            p = os.path.join(offline, name)
            if os.path.isfile(p):
                opener = gzip.open if p.endswith(".gz") else open
                with opener(p, "rt", encoding="utf-8") as fh:
                    return fh.read()
        raise BTError("no offline daily file for %s" % sym)
    cpath = os.path.join(cache, "%s-%s-%dy1d.json" % (sym.replace("&", "_"), today, years)) if cache else None
    if cpath and os.path.isfile(cpath):
        with open(cpath, encoding="utf-8") as fh:
            return fh.read()
    if not _may_fetch(today):
        raise BTError("no cached daily data for %s as of %s (a past --asof only reads the cache)" % (sym, today))
    url = "https://query2.finance.yahoo.com/v8/finance/chart/%s?range=%dy&interval=1d" % (
        urllib.parse.quote(yahoo_symbol(sym), safe=".-"), years)
    try:
        text = http_get(url)
    except (urllib.error.URLError, OSError) as e:
        raise BTError("Yahoo: %s for %s" % (getattr(e, "reason", e), sym))
    if cpath:
        os.makedirs(cache, exist_ok=True)
        with open(cpath, "w", encoding="utf-8") as fh:
            fh.write(text)
    time.sleep(PAUSE)
    return text


# ---------------------------------------------------------------- CLI

def money(x):
    return ("-" if x < 0 else "") + "₹{:,.0f}".format(abs(x))


def read_cfg(path):
    cfg = dict(DEFAULTS)
    if path and os.path.isfile(path):
        with open(path, encoding="utf-8") as fh:
            cfg.update({k: v for k, v in json.load(fh).items() if v is not None})
    return cfg


def render(doc):
    s, a = doc["summary"], doc["settings"]
    out = ["Opening-range breakout backtest on %d NSE symbols, %s to %s (%d sessions, Yahoo 5-minute bars)."
           % (len(a["symbols"]), s.get("first_day", "-"), s.get("last_day", "-"), s["sessions"]),
           "Rule: 15-min range, entry on the first 5-min close above it, stop %s, target %gR, flat by %s; "
           "slippage %g bps a fill; %s." % (a["stop_rule"], a["target_r"], a["flat_by"], a["slip_bps"],
                                            "every signal" if a["all_signals"] else
                                            "max %d trades and %s loss a day" % (a["max_trades_per_day"],
                                                                                  money(a["max_daily_loss_inr"]))),
           "Sizing: %s capital x %g leverage, max loss %s a trade, %d%% position cap."
           % (money(a["capital"]), a["leverage"], money(a["max_loss_per_trade_inr"]), a["max_position_pct"])]
    if not s["trades"]:
        out.append("No trades. Skipped: %s." % s["skipped"])
        return "\n".join(out)
    out += ["",
            "  trades          %d  (%s)" % (s["trades"], ", ".join("%s %d" % kv for kv in sorted(s["by_exit"].items()))),
            "  win rate        %.1f %% after costs" % s["win_rate"],
            "  average R       %+.3f before costs, %+.3f after" % (s["avg_r_gross"], s["avg_r_net"]),
            "  P&L             %s before costs, %s costs, %s after" % (money(s["pnl_gross"]), money(s["costs"]),
                                                                    money(s["pnl_net"])),
            "  profit factor   %s" % (s["profit_factor"] if s["profit_factor"] is not None else "-"),
            "  max drawdown    %s (account %s -> %s)" % (money(s["max_drawdown"]), money(a["capital"]),
                                                       money(s["end_equity"]))]
    ci = doc.get("avg_r_net_90")
    if ci:
        out.append("  avg R, 90%% range from resampling: %+.3f to %+.3f%s" % (
            ci[0], ci[1], " (includes 0: the sample cannot tell an edge from none)" if ci[0] <= 0 <= ci[1] else ""))
    sk = {k: v for k, v in s["skipped"].items() if v}
    if sk:
        out.append("  skipped signals: " + ", ".join("%s %d" % kv for kv in sk.items()))
    bs = doc["by_symbol"]
    if len(bs) > 1:
        out.append("  best: " + ", ".join("%s %s (%d)" % (b["symbol"], money(b["net"]), b["trades"]) for b in bs[:3]))
        out.append("  worst: " + ", ".join("%s %s (%d)" % (b["symbol"], money(b["net"]), b["trades"]) for b in bs[-3:]))
    out += ["", NOTE]
    return "\n".join(out)


def cmd_run(a):
    cfg = read_cfg(a.config)
    for k in ("max_loss_per_trade_inr", "max_trades_per_day", "max_daily_loss_inr"):
        v = getattr(a, k.replace("_inr", ""), None)
        if v is not None:
            cfg[k] = v
    if a.symbols:
        syms = [s.strip().upper() for s in a.symbols.split(",") if s.strip()]
    elif a.universe:
        with open(a.universe, encoding="utf-8") as fh:
            syms = [ln.split("|")[0].strip().upper() for ln in fh if ln.strip() and not ln.startswith("#")]
    else:
        syms = nifty50(a.offline)
    if a.limit:
        syms = syms[:a.limit]
    if a.source == "nse":
        raise BTError("the intraday ORB needs 5-minute bars; NSE's bhavcopies are end of day: use --source yahoo")
    asof = asof_date(a)
    before = datetime.date.fromisoformat(a.before) if a.before else asof + datetime.timedelta(days=1)
    today = asof.isoformat()
    charts, failed = {}, {}
    for i, s in enumerate(syms):
        if not a.offline and not a.quiet and i and i % 10 == 0:
            print("  fetched %d of %d charts..." % (i, len(syms)), file=sys.stderr)
        try:
            days = sessions(load_chart(s, a.offline, a.cache, today), s, before)
        except BTError as e:
            failed[s] = str(e)
            continue
        charts[s] = {d: b for d, b in days.items() if d.weekday() < 5 and d.isoformat() not in NSE_HOLIDAYS}
    if not charts:
        raise BTError("no charts: " + "; ".join("%s %s" % kv for kv in list(failed.items())[:3]))
    costs = dict(COSTS, **cfg["costs"]) if cfg.get("costs") else COSTS  # COSTS itself = the dated core schedule
    capital = a.capital if a.capital is not None else cfg["budget"]
    trades, summary = backtest(charts, cfg, a.stop, a.target_r, a.slip_bps, a.all_signals, capital, a.leverage, costs)
    doc = {"created_by": "trader-backtest", "created_at": datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "settings": {"symbols": sorted(charts), "failed": failed, "stop_rule": a.stop, "target_r": a.target_r,
                        "slip_bps": a.slip_bps, "all_signals": a.all_signals, "capital": capital,
                        "leverage": a.leverage, "max_position_pct": cfg["max_position_pct"],
                        "max_loss_per_trade_inr": cfg["max_loss_per_trade_inr"],
                        "max_daily_loss_inr": cfg["max_daily_loss_inr"],
                        "max_trades_per_day": cfg["max_trades_per_day"],
                        "no_entries_after": cfg["no_entries_after"], "flat_by": cfg["flat_by"], "costs": costs,
                        "cost_source": COST_SOURCE if costs is COSTS else "config override"},
           "summary": summary, "by_symbol": by_symbol(trades), "avg_r_net_90": bootstrap_avg_r(trades),
           "note": NOTE, "trades": trades}
    if not a.no_write:
        d = os.path.dirname(a.out)
        if d:
            os.makedirs(d, exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as fh:
            json.dump(doc, fh, indent=1)
            fh.write("\n")
    if a.json:
        print(json.dumps({k: v for k, v in doc.items() if k != "trades"}, indent=2))
    else:
        print(render(doc))
        if failed:
            print("No data for %d symbol(s): %s." % (len(failed), ", ".join(sorted(failed)[:8])))
        if not a.no_write:
            print("Wrote %s (%d trades)." % (a.out, len(trades)))
    return 0 if trades else 1


def cmd_show(a):
    if not os.path.isfile(a.path):
        raise BTError("no backtest at %s: run backtest.py run first" % a.path)
    with open(a.path, encoding="utf-8") as fh:
        print(render(json.load(fh)))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Backtest the opening-range breakout on NSE bars (trader-backtest).")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("run")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--symbols", help="comma-separated NSE symbols (default: the Nifty 50)")
    g.add_argument("--universe", help="a SYMBOL|Name file, like trader/universe.txt")
    p.add_argument("--limit", type=int)
    p.add_argument("--config", default="trader/config.json")
    p.add_argument("--stop", choices=["or-mid", "or-low"], default="or-mid")
    p.add_argument("--target-r", type=float, default=2.0)
    p.add_argument("--slip-bps", type=float, default=3.0, help="slippage per fill, basis points (3)")
    p.add_argument("--capital", type=float, help="account size (default: budget in the config)")
    p.add_argument("--leverage", type=float, default=1.0, help="MIS exposure multiple (1 = cash only)")
    p.add_argument("--max-loss-per-trade", type=float)
    p.add_argument("--max-trades-per-day", type=int)
    p.add_argument("--max-daily-loss", type=float)
    p.add_argument("--all-signals", action="store_true", help="every signal, no daily limits")
    p.add_argument("--before", help="only sessions before this date, YYYY-MM-DD (default: through today)")
    p.add_argument("--offline", metavar="DIR")
    p.add_argument("--asof", help="replay the data cached on this date, YYYY-MM-DD (default: today)")
    p.add_argument("--source", choices=["yahoo", "nse"], default="yahoo",
                   help="daily bars: Yahoo (cached) or NSE's official adjusted data (needs --data-root)")
    p.add_argument("--data-root", default="data", help="india_quant data folder for --source nse")
    p.add_argument("--cache", default="trader/cache")
    p.add_argument("--out", default="trader/backtest.json")
    p.add_argument("--no-write", action="store_true")
    p.add_argument("--quiet", action="store_true")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("daily", help="the scanner's daily setups over years of daily bars")
    p.add_argument("--symbols", help="comma-separated NSE symbols (default: the Nifty 50)")
    p.add_argument("--limit", type=int)
    p.add_argument("--years", type=int, default=5)
    p.add_argument("--hold", choices=["swing", "day"], default="swing")
    p.add_argument("--days", type=int, default=5, help="swing: sessions to hold at most (5)")
    p.add_argument("--atr-stop", type=float, help="stop in ATRs under the entry (swing 1.5, day 0.5)")
    p.add_argument("--target-r", type=float, default=2.0)
    p.add_argument("--slip-bps", type=float, default=3.0)
    p.add_argument("--window", type=int, default=63, help="closes the setups look at (63, the scanner's 3 months)")
    p.add_argument("--config", default="trader/config.json")
    p.add_argument("--offline", metavar="DIR")
    p.add_argument("--asof", help="replay the data cached on this date, YYYY-MM-DD (default: today)")
    p.add_argument("--source", choices=["yahoo", "nse"], default="yahoo",
                   help="daily bars: Yahoo (cached) or NSE's official adjusted data (needs --data-root)")
    p.add_argument("--data-root", default="data", help="india_quant data folder for --source nse")
    p.add_argument("--cache", default="trader/cache")
    p.add_argument("--out", default="trader/backtest-daily.json")
    p.add_argument("--no-write", action="store_true")
    p.add_argument("--quiet", action="store_true")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("validate", help="the go-live test for one setup -> trader/validation.json")
    p.add_argument("--setup", required=True, help="oversold, bull_flag, ... or orb (the intraday breakout)")
    p.add_argument("--years", type=int, default=5)
    p.add_argument("--days", type=int, default=5, help="swing: sessions to hold at most (5)")
    p.add_argument("--atr-stop", type=float)
    p.add_argument("--target-r", type=float, default=2.0)
    p.add_argument("--min-trades", type=int, default=300)
    p.add_argument("--config", default="trader/config.json")
    p.add_argument("--offline", metavar="DIR")
    p.add_argument("--asof", help="replay the data cached on this date, YYYY-MM-DD (default: today)")
    p.add_argument("--source", choices=["yahoo", "nse"], default="yahoo",
                   help="daily bars: Yahoo (cached) or NSE's official adjusted data (needs --data-root)")
    p.add_argument("--data-root", default="data", help="india_quant data folder for --source nse")
    p.add_argument("--cache", default="trader/cache")
    p.add_argument("--out", default="trader/validation.json")
    p.add_argument("--no-write", action="store_true")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("show")
    p.add_argument("path", nargs="?", default="trader/backtest.json")
    a = ap.parse_args(argv)
    if not a.cmd:
        ap.print_help()
        return 1
    try:
        return {"run": cmd_run, "show": cmd_show, "daily": cmd_daily, "validate": cmd_validate}[a.cmd](a)
    except BTError as e:
        print("backtest.py: %s" % e, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
