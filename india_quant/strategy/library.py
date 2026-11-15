"""The strategy library: every strategy as a versioned Definition plus causal code.

Ported (already tested and published, reproduced exactly by tests/test_strategy.py):
  daily setups from trader-scanner (5), rsi2_trend, high52_trend, momentum_12_1, orb_15m.
New (Phase 2: defined and unit-tested only; NOT backtested until Phase 3 freezes a holdout):
  trend_pullback, rs_momentum, rvol_breakout, volatility_expansion, sector_momentum,
  vwap_reclaim, intraday_mean_reversion, gap_and_go.

Context keys a strategy may read (all causal, keyed by date):
  market_up       {date: True when the Nifty 50 closed above its 200-day average}
  index_close     {date: Nifty 50 close}
  industry        {symbol: industry label} (today's NSE labels: see sector_momentum's data_status)
  prev_close      the previous session's last close (intraday, supplied by the engine)
"""

from . import features as F
from .base import Definition, ExitPlan, Strategy

OPEN_MIN = 9 * 60 + 15


def bar_of(hhmm):
    """'15:15' -> index of the 5-minute bar that closes then."""
    h, m = map(int, hhmm.split(":"))
    return (h * 60 + m - OPEN_MIN) // 5 - 1


def _regime(context, d):
    up = (context.get("market_up") or {}).get(d)
    return None if up is None else ("nifty_above_200d" if up else "nifty_below_200d")


# ---------------------------------------------------------------- the scanner's daily setups (ported)

def find_setups(c):
    """trader-scanner's find_setups on a window of closes (same rules, tested for equality)."""
    last = c[-1]
    hi20 = max(c[-21:-1])
    ma20 = sum(c[-20:]) / 20.0
    ma20_prev = sum(c[-21:-1]) / 20.0
    run = c[-6] / c[-16] - 1
    rng5 = (max(c[-5:]) - min(c[-5:])) / last
    r = F.rsi(c, 14)[-1]
    r_prev = F.rsi(c[:-1], 14)[-1]
    tags = []
    if last > hi20:
        tags.append("breakout_20d")
    if run > 0.10 and rng5 < 0.05:
        tags.append("bull_flag")
    if c[-2] < ma20_prev and last > ma20:
        tags.append("reclaim_ma20")
    if r is not None and r < 30:
        tags.append("oversold")
    if r_prev is not None and r_prev < 30 and last > c[-2]:
        tags.append("oversold_bounce")
    return tags


SETUP_TEXT = {
    "breakout_20d": "the close is above every close of the 20 sessions before it",
    "bull_flag": "up more than 10 % over the 10 sessions before the last 5, then the last 5 closes inside a 5 % range",
    "reclaim_ma20": "the close before was under its 20-day average, this close is above it",
    "oversold": "RSI 14 (Wilder) under 30",
    "oversold_bounce": "RSI 14 was under 30 the session before and this close is up",
}


class ScannerSetup(Strategy):
    """One of trader-scanner's daily setups, traded as a swing: next open, 1.5 ATR stop, 2R, 5 sessions."""
    SETUP = None
    WINDOW = 63

    def prepare(self, bars, context):
        return {"c": [b["c"] for b in bars], "atr": F.atr(bars, 14)}

    def signal_at(self, i, bars, f, ctx):
        p = self.definition.p
        if i < max(self.WINDOW, 15) or bars[i]["c"] < p["min_price"] or f["atr"][i] is None:
            return None
        if self.SETUP not in find_setups(f["c"][i - self.WINDOW + 1:i + 1]):
            return None
        return self._signal(None, bars, i, p["atr_stop"] * f["atr"][i], p["target_r"], SETUP_TEXT[self.SETUP],
                            {"atr14": f["atr"][i]}, _regime(ctx, bars[i]["d"]))

    def exit_plan(self, i, bars, f, ctx):
        p = self.definition.p
        return ExitPlan(p["atr_stop"] * f["atr"][i], p["target_r"], max_bars=p["max_bars"])


def _setup_definition(key):
    return Definition(
        id=key, version="1", name="Scanner setup: " + key.replace("_", " "),
        hypothesis="Stocks that just showed this daily pattern (%s) tend to continue in the pattern's direction "
                   "over the next days." % SETUP_TEXT[key],
        source="trader-scanner daily setups (this repository, 2026); classic chart-pattern practice",
        kind="per_stock", timeframe="daily", universe="NSE EQ stocks (Nifty 50 / Next 50 lists), close >= Rs 50",
        required_data=("daily OHLC",),
        params=(("window", 63), ("min_price", 50.0), ("atr_stop", 1.5), ("target_r", 2.0), ("max_bars", 5)),
        entry="When the setup fires at a close, buy the next session's open.",
        exit="Target 2R, else sell at the close of the 5th session after entry.",
        stop="1.5 x ATR(14) at the signal close, below the entry open, rounded down to the tick grid.",
        risks="Results published in research/RERUN_PHASE1C.md: every setup lost after costs.")


def _setup_class(key):
    return type("Setup_" + key, (ScannerSetup,), {"SETUP": key, "DEFINITION": _setup_definition(key)})


SETUPS = {k: _setup_class(k) for k in SETUP_TEXT}


class ScannerSetupV2(ScannerSetup):
    """Version 2 (research/PREREGISTRATION_BATCH3.md): identical to v1 except the Rs 50 minimum price, which reads the
    AS-TRADED close of the signal day (bar "cr"). v1 read the split-adjusted close, which depends on corporate actions
    made after the signal (the causality audit's price-scale test flagged it). A bar without "cr" gives no signal."""

    def signal_at(self, i, bars, f, ctx):
        cr = bars[i].get("cr", bars[i].get("raw_c"))          # research bars: "cr"; the engine's warm-up bars: "raw_c"
        if cr is None or cr < self.definition.p["min_price"]:
            return None
        p = self.definition.p
        if i < max(self.WINDOW, 15) or f["atr"][i] is None:
            return None
        if self.SETUP not in find_setups(f["c"][i - self.WINDOW + 1:i + 1]):
            return None
        return self._signal(None, bars, i, p["atr_stop"] * f["atr"][i], p["target_r"], SETUP_TEXT[self.SETUP],
                            {"atr14": f["atr"][i], "close_as_traded": cr}, _regime(ctx, bars[i]["d"]))


def _setup_definition_v2(key):
    import dataclasses
    d = _setup_definition(key)
    return dataclasses.replace(
        d, version="2", universe="NSE EQ stocks (point-in-time liquid universe), AS-TRADED close >= Rs 50 on the signal day",
        entry="When the setup fires at a close whose as-traded (unadjusted) price is at least Rs 50, buy the next "
              "session's open.",
        risks="v2 of a rejected v1: only the minimum-price rule changes (look-ahead through split adjustment removed). "
              "Pre-registered in research/PREREGISTRATION_BATCH3.md before any v2 run.")


SETUPS_V2 = {k: type("SetupV2_" + k, (ScannerSetupV2,), {"SETUP": k, "DEFINITION": _setup_definition_v2(k)})
             for k in SETUP_TEXT}


# ---------------------------------------------------------------- pre-registered swing strategies (ported)

class RSI2Trend(Strategy):
    DEFINITION = Definition(
        id="rsi2_trend", version="1", name="RSI(2) pullback in an uptrend",
        hypothesis="Short, sharp pullbacks inside a long-term uptrend revert within days.",
        source="Connors and Alvarez, Short Term Trading Strategies That Work (2008); research/PREREGISTRATION.md",
        kind="per_stock", timeframe="daily", universe="NSE EQ stocks (Nifty 50 / Next 50 lists)",
        required_data=("daily OHLC", "Nifty 50 close"),
        params=(("ma_long", 200), ("rsi_n", 2), ("rsi_below", 10.0), ("exit_ma", 5), ("atr_stop", 2.5),
                ("max_bars", 10)),
        entry="Close above its 200-day average, RSI(2) under 10, and the Nifty 50 above its 200-day: buy next open.",
        exit="First close above the 5-day average, sold at the next open; or the close of the 10th session.",
        stop="2.5 x ATR(14) below the entry open.",
        time_rules="No entries while the Nifty 50 is below its 200-day average.",
        risks="Pre-registered 2026-11-01; FAILED the go-live test (research/RESULTS.md).")

    def prepare(self, bars, ctx):
        c = [b["c"] for b in bars]
        p = self.definition.p
        return {"c": c, "ma200": F.sma(c, p["ma_long"]), "ma5": F.sma(c, p["exit_ma"]),
                "rsi": F.rsi(c, p["rsi_n"]), "atr": F.atr(bars, 14)}

    def _base(self, i, bars, f, ctx):
        return (i >= 200 and f["ma200"][i] is not None and f["c"][i] > f["ma200"][i]
                and (ctx.get("market_up") or {}).get(bars[i]["d"]) and f["atr"][i] is not None)

    def signal_at(self, i, bars, f, ctx):
        p = self.definition.p
        if not self._base(i, bars, f, ctx) or f["rsi"][i] is None or f["rsi"][i] >= p["rsi_below"]:
            return None
        return self._signal(None, bars, i, p["atr_stop"] * f["atr"][i], None, "RSI(2) %.1f in an uptrend" % f["rsi"][i],
                            {"rsi2": f["rsi"][i]}, _regime(ctx, bars[i]["d"]))

    def exit_plan(self, i, bars, f, ctx):
        p = self.definition.p
        c, ma5 = f["c"], f["ma5"]
        return ExitPlan(p["atr_stop"] * f["atr"][i], None, p["max_bars"],
                        lambda j: ma5[j] is not None and c[j] > ma5[j])


class High52Trend(RSI2Trend):
    DEFINITION = Definition(
        id="high52_trend", version="1", name="52-week-high trend following",
        hypothesis="Stocks closing at a 52-week high keep outperforming: investors anchor on the old high.",
        source="George and Hwang, The 52-Week High and Momentum Investing (2004); research/PREREGISTRATION.md",
        kind="per_stock", timeframe="daily", universe="NSE EQ stocks (Nifty 50 / Next 50 lists)",
        required_data=("daily OHLC", "Nifty 50 close"),
        params=(("lookback", 251), ("exit_ma", 20), ("atr_stop", 3.0), ("max_bars", 40)),
        entry="A close at or above the highest close of the previous 251 sessions, above its 200-day average, "
              "Nifty 50 above its 200-day: buy next open.",
        exit="First close below the 20-day average, sold at the next open; or the close of the 40th session.",
        stop="3 x ATR(14) below the entry open.",
        time_rules="No entries while the Nifty 50 is below its 200-day average.",
        risks="Pre-registered 2026-11-01; FAILED the go-live test (research/RESULTS.md).")

    def prepare(self, bars, ctx):
        c = [b["c"] for b in bars]
        return {"c": c, "ma200": F.sma(c, 200), "ma20": F.sma(c, 20), "atr": F.atr(bars, 14),
                "prior_high": F.highest(c, 251, include_current=False)}

    def signal_at(self, i, bars, f, ctx):
        p = self.definition.p
        if not self._base(i, bars, f, ctx) or f["prior_high"][i] is None or f["c"][i] < f["prior_high"][i]:
            return None
        return self._signal(None, bars, i, p["atr_stop"] * f["atr"][i], None, "close at a 52-week high",
                            {"prior_high": f["prior_high"][i]}, _regime(ctx, bars[i]["d"]))

    def exit_plan(self, i, bars, f, ctx):
        p = self.definition.p
        c, ma20 = f["c"], f["ma20"]
        return ExitPlan(p["atr_stop"] * f["atr"][i], None, p["max_bars"],
                        lambda j: ma20[j] is not None and c[j] < ma20[j])


def first_sessions_of_month(calendar):
    out, seen = [], set()
    for d in calendar:
        if (d.year, d.month) not in seen:
            seen.add((d.year, d.month))
            out.append(d)
    return out


class Momentum12_1(Strategy):
    DEFINITION = Definition(
        id="momentum_12_1", version="1", name="Cross-sectional momentum, 12-1 months, monthly",
        hypothesis="Stocks with the strongest returns over the past year (skipping the last month) keep "
                   "outperforming over the next month.",
        source="Jegadeesh and Titman (1993); NSE Nifty200 Momentum 30 methodology; research/PREREGISTRATION.md",
        kind="cross_sectional", timeframe="daily", universe="NSE EQ stocks (Nifty 50 / Next 50 lists)",
        required_data=("daily OHLC", "Nifty 50 close"),
        params=(("lookback", 252), ("skip", 21), ("top", 10), ("atr_stop", 3.0)),
        entry="On the first session of each month (Nifty 50 above its 200-day): rank by the return from 252 to 21 "
              "sessions ago among stocks above their 200-day average; buy the top 10 at the next open.",
        exit="Sell at the open of the first session of the next month.",
        stop="3 x ATR(14) below the entry open.",
        risks="Pre-registered 2026-11-01; FAILED the go-live test: lost over the last 12 months (research/RESULTS.md).")

    def prepare(self, bars, ctx):
        c = [b["c"] for b in bars]
        return {"c": c, "ma200": F.sma(c, 200), "atr": F.atr(bars, 14)}

    def rebalance_dates(self, calendar):
        return first_sessions_of_month(calendar)

    def _score(self, i, f):
        p = self.definition.p
        c = f["c"]
        return c[i - p["skip"]] / c[i - p["lookback"]] - 1

    def _eligible(self, i, f):
        return i >= self.definition.p["lookback"] and f["ma200"][i] is not None and f["atr"][i] is not None \
            and f["c"][i] > f["ma200"][i]

    def select(self, d, snapshot, ctx):
        if not (ctx.get("market_up") or {}).get(d):
            return []
        p = self.definition.p
        ranked = sorted(((self._score(i, f), s, i, bars, f) for s, (i, bars, f) in snapshot.items()
                         if self._eligible(i, f)), key=lambda x: (-x[0], x[1]))
        out = []
        for score, s, i, bars, f in ranked[:p["top"]]:
            sig = self._signal(s, bars, i, p["atr_stop"] * f["atr"][i], None, "momentum rank, score %+.1f %%" % (score * 100),
                               {"score": score}, _regime(ctx, d))
            sig.instrument = s
            out.append(sig)
        return out

    def exit_plan(self, i, bars, f, ctx):
        return ExitPlan(self.definition.p["atr_stop"] * f["atr"][i])


# ---------------------------------------------------------------- intraday ORB (ported)

class ORB15(Strategy):
    DEFINITION = Definition(
        id="orb_15m", version="1", name="Opening-range breakout, 15 minutes",
        hypothesis="A 5-minute close above the first 15 minutes' high starts an intraday move up.",
        source="Toby Crabel, Day Trading with Short Term Price Patterns (1990); trader-entry / trader-exit rules",
        kind="intraday", timeframe="intraday_5m", universe="NSE EQ stocks (Nifty 50 / Next 50 lists)",
        required_data=("5-minute OHLC",),
        params=(("or_bars", 3), ("target_r", 2.0), ("last_entry", "15:00"), ("flat_by", "15:15")),
        entry="The first completed 5-minute bar after 9:30 that closes above the 9:15-9:30 high, at its close.",
        exit="Target 2R, else the close of the bar ending 15:15.",
        stop="The opening-range midpoint, rounded down to the tick grid; refused if under 0.05 % of the price.",
        time_rules="No entry after 15:00; flat by 15:15 (MIS square-off starts about 15:20).",
        risks="FAILED the go-live test on 60 sessions (research/RERUN_PHASE1C.md).")

    def flat_bar(self, ctx):
        return bar_of(self.definition.p["flat_by"])

    def session_signal(self, day, ctx):
        p = self.definition.p
        n = p["or_bars"]
        if any(b is None for b in day[:n]):
            return None
        oh, ol = max(b["h"] for b in day[:n]), min(b["l"] for b in day[:n])
        for k in range(n, min(bar_of(p["last_entry"]), len(day) - 1) + 1):
            b = day[k]
            if b is not None and b["c"] > oh:
                return k, (oh + ol) / 2, p["target_r"], "closed above the opening range", {"or_high": oh, "or_low": ol}
        return None


# ---------------------------------------------------------------- NEW: daily (defined, not yet tested)

class TrendPullback(Strategy):
    DEFINITION = Definition(
        id="trend_pullback", version="1", name="Trend pullback",
        hypothesis="In an established uptrend, a short momentum dip that turns back up resumes the trend.",
        source="Practitioner trend-pullback rules (e.g. Alexander Elder, Trading for a Living, 1993)",
        kind="per_stock", timeframe="daily", universe="NSE EQ stocks (Nifty 50 / Next 50 lists)",
        required_data=("daily OHLC", "Nifty 50 close"),
        params=(("fast", 50), ("slow", 200), ("rsi_n", 14), ("rsi_level", 40.0), ("atr_stop", 2.0),
                ("target_r", 2.0), ("max_bars", 10)),
        entry="50-day average above the 200-day and the close above the 50-day; RSI(14) was under 40 the session "
              "before and closes at or above 40 now; Nifty 50 above its 200-day: buy next open.",
        exit="Target 2R, else the close of the 10th session.",
        stop="2 x ATR(14) below the entry open.",
        time_rules="No entries while the Nifty 50 is below its 200-day average.")

    def prepare(self, bars, ctx):
        c = [b["c"] for b in bars]
        p = self.definition.p
        return {"c": c, "fast": F.sma(c, p["fast"]), "slow": F.sma(c, p["slow"]), "rsi": F.rsi(c, p["rsi_n"]),
                "atr": F.atr(bars, 14)}

    def signal_at(self, i, bars, f, ctx):
        p = self.definition.p
        if i < 1 or None in (f["fast"][i], f["slow"][i], f["rsi"][i], f["rsi"][i - 1], f["atr"][i]):
            return None
        if not (ctx.get("market_up") or {}).get(bars[i]["d"]):
            return None
        if f["fast"][i] > f["slow"][i] and f["c"][i] > f["fast"][i] and f["rsi"][i - 1] < p["rsi_level"] <= f["rsi"][i]:
            return self._signal(None, bars, i, p["atr_stop"] * f["atr"][i], p["target_r"], "RSI turned up in an uptrend",
                                {"rsi14": f["rsi"][i]}, _regime(ctx, bars[i]["d"]))
        return None

    def exit_plan(self, i, bars, f, ctx):
        p = self.definition.p
        return ExitPlan(p["atr_stop"] * f["atr"][i], p["target_r"], max_bars=p["max_bars"])


class RVolBreakout(Strategy):
    DEFINITION = Definition(
        id="rvol_breakout", version="1", name="Relative-volume breakout",
        hypothesis="A 20-day closing breakout on at least twice the normal volume reflects real demand and "
                   "follows through more often than a quiet breakout.",
        source="Volume-confirmation practice (e.g. William O'Neil, How to Make Money in Stocks)",
        kind="per_stock", timeframe="daily", universe="NSE EQ stocks (Nifty 50 / Next 50 lists)",
        required_data=("daily OHLC", "daily volume"),
        params=(("lookback", 20), ("rvol_min", 2.0), ("close_in_top", 0.25), ("atr_stop", 1.5), ("target_r", 2.0),
                ("max_bars", 10)),
        entry="The close is above every close of the previous 20 sessions, volume is at least 2x its 20-session "
              "average, and the close is in the top quarter of the day's range: buy next open.",
        exit="Target 2R, else the close of the 10th session.",
        stop="1.5 x ATR(14) below the entry open.")

    def prepare(self, bars, ctx):
        c = [b["c"] for b in bars]
        return {"c": c, "prior_high": F.highest(c, 20, include_current=False),
                "rvol": F.relative_volume(bars, 20), "atr": F.atr(bars, 14)}

    def signal_at(self, i, bars, f, ctx):
        p = self.definition.p
        b = bars[i]
        if None in (f["prior_high"][i], f["rvol"][i], f["atr"][i]) or b["h"] <= b["l"]:
            return None
        top = (b["c"] - b["l"]) / (b["h"] - b["l"]) >= 1 - p["close_in_top"]
        if f["c"][i] > f["prior_high"][i] and f["rvol"][i] >= p["rvol_min"] and top:
            return self._signal(None, bars, i, p["atr_stop"] * f["atr"][i], p["target_r"],
                                "20-day breakout on %.1fx volume" % f["rvol"][i], {"rvol": f["rvol"][i]},
                                _regime(ctx, b["d"]))
        return None

    def exit_plan(self, i, bars, f, ctx):
        p = self.definition.p
        return ExitPlan(p["atr_stop"] * f["atr"][i], p["target_r"], max_bars=p["max_bars"])


class VolatilityExpansion(Strategy):
    DEFINITION = Definition(
        id="volatility_expansion", version="1", name="Volatility expansion after NR7",
        hypothesis="After the narrowest range of 7 sessions (volatility contraction), a close above that day's "
                   "high starts a range expansion upward.",
        source="Toby Crabel, Day Trading with Short Term Price Patterns (1990), NR7",
        kind="per_stock", timeframe="daily", universe="NSE EQ stocks (Nifty 50 / Next 50 lists)",
        required_data=("daily OHLC",),
        params=(("nr", 7), ("atr_stop", 1.0), ("target_r", 2.0), ("max_bars", 5)),
        entry="The previous session was an NR7 (smallest high-low range of the last 7) and this session closes "
              "above that session's high: buy next open.",
        exit="Target 2R, else the close of the 5th session.",
        stop="1 x ATR(14) below the entry open.")

    def prepare(self, bars, ctx):
        return {"nr": F.narrowest_range(bars, self.definition.p["nr"]), "atr": F.atr(bars, 14)}

    def signal_at(self, i, bars, f, ctx):
        p = self.definition.p
        if i < 1 or not f["nr"][i - 1] or f["atr"][i] is None:
            return None
        if bars[i]["c"] > bars[i - 1]["h"]:
            return self._signal(None, bars, i, p["atr_stop"] * f["atr"][i], p["target_r"], "close above an NR7 day's high",
                                {"nr7_high": bars[i - 1]["h"]}, _regime(ctx, bars[i]["d"]))
        return None

    def exit_plan(self, i, bars, f, ctx):
        p = self.definition.p
        return ExitPlan(p["atr_stop"] * f["atr"][i], p["target_r"], max_bars=p["max_bars"])


# ---------------------------------------------------------------- NEW: cross-sectional (defined, not yet tested)

class RSMomentum(Momentum12_1):
    DEFINITION = Definition(
        id="rs_momentum", version="1", name="Relative-strength momentum vs the Nifty 50, monthly",
        hypothesis="Stocks beating the Nifty 50 over the last 3 months keep beating it over the next month.",
        source="Relative-strength investing (e.g. Levy, Relative Strength as a Criterion for Investment Selection, 1967)",
        kind="cross_sectional", timeframe="daily", universe="NSE EQ stocks (Nifty 50 / Next 50 lists)",
        required_data=("daily OHLC", "Nifty 50 close"),
        params=(("lookback", 63), ("top", 10), ("trend_ma", 50), ("atr_stop", 3.0)),
        entry="On the first session of each month (Nifty 50 above its 200-day): among stocks above their 50-day "
              "average, rank by 63-session return minus the Nifty 50's; buy the top 10 with a positive excess "
              "return at the next open.",
        exit="Sell at the open of the first session of the next month.",
        stop="3 x ATR(14) below the entry open.")

    def prepare(self, bars, ctx):
        c = [b["c"] for b in bars]
        return {"c": c, "d": [b["d"] for b in bars], "ma": F.sma(c, self.definition.p["trend_ma"]),
                "atr": F.atr(bars, 14)}

    def _eligible(self, i, f):
        return i >= self.definition.p["lookback"] and f["ma"][i] is not None and f["atr"][i] is not None \
            and f["c"][i] > f["ma"][i]

    def select(self, d, snapshot, ctx):
        if not (ctx.get("market_up") or {}).get(d):
            return []
        p = self.definition.p
        idx = ctx.get("index_close") or {}
        ranked = []
        for s, (i, bars, f) in snapshot.items():
            if not self._eligible(i, f):
                continue
            d0 = f["d"][i - p["lookback"]]
            if d0 not in idx or d not in idx:
                continue
            ex = (f["c"][i] / f["c"][i - p["lookback"]] - 1) - (idx[d] / idx[d0] - 1)
            if ex > 0:
                ranked.append((ex, s, i, bars, f))
        ranked.sort(key=lambda x: (-x[0], x[1]))
        out = []
        for ex, s, i, bars, f in ranked[:p["top"]]:
            sig = self._signal(s, bars, i, p["atr_stop"] * f["atr"][i], None, "beat the Nifty by %+.1f %%" % (ex * 100),
                               {"excess": ex}, _regime(ctx, d))
            sig.instrument = s
            out.append(sig)
        return out


class SectorMomentum(Momentum12_1):
    DEFINITION = Definition(
        id="sector_momentum", version="1", name="Sector momentum, monthly",
        hypothesis="Industries that led over the last 3 months keep leading; their strongest members benefit most.",
        source="Moskowitz and Grinblatt, Do Industries Explain Momentum? (1999)",
        kind="cross_sectional", timeframe="daily", universe="NSE EQ stocks (Nifty 50 / Next 50 lists)",
        required_data=("daily OHLC", "Nifty 50 close", "industry labels"),
        params=(("lookback", 63), ("top_industries", 2), ("per_industry", 3), ("trend_ma", 50), ("atr_stop", 3.0)),
        entry="On the first session of each month (Nifty 50 above its 200-day): average the 63-session return of "
              "each industry's stocks; in the 2 best industries buy the 3 strongest stocks above their 50-day "
              "average at the next open.",
        exit="Sell at the open of the first session of the next month.",
        stop="3 x ATR(14) below the entry open.",
        data_status="testable with TODAY's NSE industry labels only (no free label history): a look-ahead in "
                    "classification that research reports must state")

    def prepare(self, bars, ctx):
        c = [b["c"] for b in bars]
        return {"c": c, "ma": F.sma(c, self.definition.p["trend_ma"]), "atr": F.atr(bars, 14)}

    _eligible = RSMomentum._eligible

    def select(self, d, snapshot, ctx):
        if not (ctx.get("market_up") or {}).get(d):
            return []
        p = self.definition.p
        labels = ctx.get("industry") or {}
        by_ind = {}
        for s, (i, bars, f) in snapshot.items():
            if s in labels and self._eligible(i, f):
                ret = f["c"][i] / f["c"][i - p["lookback"]] - 1
                by_ind.setdefault(labels[s], []).append((ret, s, i, bars, f))
        best = sorted(by_ind, key=lambda k: (-sum(x[0] for x in by_ind[k]) / len(by_ind[k]), k))[:p["top_industries"]]
        out = []
        for ind in best:
            for ret, s, i, bars, f in sorted(by_ind[ind], key=lambda x: (-x[0], x[1]))[:p["per_industry"]]:
                sig = self._signal(s, bars, i, p["atr_stop"] * f["atr"][i], None,
                                   "%s leads; stock %+.1f %%" % (ind, ret * 100), {"industry": ind, "ret": ret},
                                   _regime(ctx, d))
                sig.instrument = s
                out.append(sig)
        return out


# ---------------------------------------------------------------- NEW: intraday (defined, not yet tested)

def _day_of(b):
    return b["t"].date() if hasattr(b.get("t"), "date") else b.get("d")


class VWAPReclaim(ORB15):
    DEFINITION = Definition(
        id="vwap_reclaim", version="1", name="VWAP reclaim",
        hypothesis="A stock that spent the first part of the session below its VWAP and closes back above it has "
                   "absorbed the selling; buyers regain control into the afternoon.",
        source="Intraday VWAP practice (institutional execution benchmark used as support/resistance)",
        kind="intraday", timeframe="intraday_5m", universe="NSE EQ stocks (Nifty 50 / Next 50 lists)",
        required_data=("5-minute OHLC", "5-minute volume"),
        params=(("first_bar", 9), ("below_bars", 6), ("target_r", 1.5), ("last_entry", "14:30"), ("flat_by", "15:15")),
        entry="From the 10:00 bar on: the first 5-minute close above the session VWAP after at least 6 consecutive "
              "closes below it; enter at that close.",
        exit="Target 1.5R, else the close of the bar ending 15:15.",
        stop="The session's lowest low so far, rounded down to the tick grid.",
        time_rules="No entry after 14:30; flat by 15:15.")

    def session_signal(self, day, ctx):
        p = self.definition.p
        bars = [b for b in day if b is not None]
        if len(bars) < p["first_bar"] + 1:
            return None
        vw = F.session_vwap(bars, lambda b: 0)
        below, low = 0, None
        pos = {id(b): k for k, b in enumerate(day) if b is not None}
        for j, b in enumerate(bars):
            low = b["l"] if low is None else min(low, b["l"])
            k = pos[id(b)]
            if k > bar_of(p["last_entry"]):
                break
            if vw[j] is None:
                continue
            if b["c"] < vw[j]:
                below += 1
                continue
            if k >= p["first_bar"] and below >= p["below_bars"]:
                return k, low, p["target_r"], "closed back above VWAP after %d bars below" % below, {"vwap": vw[j]}
            below = 0
        return None


class IntradayMeanReversion(ORB15):
    DEFINITION = Definition(
        id="intraday_mean_reversion", version="1", name="Intraday mean reversion to VWAP",
        hypothesis="An intraday overshoot far below VWAP on oversold 5-minute RSI tends to snap back toward VWAP.",
        source="Intraday mean-reversion practice (VWAP bands, short-term RSI extremes)",
        kind="intraday", timeframe="intraday_5m", universe="NSE EQ stocks (Nifty 50 / Next 50 lists)",
        required_data=("5-minute OHLC", "5-minute volume"),
        params=(("first_bar", 15), ("atr_n", 14), ("atr_below", 2.0), ("rsi_n", 14), ("rsi_below", 25.0),
                ("atr_stop", 1.0), ("target_r", 1.0), ("last_entry", "14:30"), ("flat_by", "15:15")),
        entry="From the 10:30 bar on: a 5-minute close at least 2 x ATR(14, 5-minute) below the session VWAP with "
              "RSI(14, 5-minute) under 25; enter at that close.",
        exit="Target 1R, else the close of the bar ending 15:15.",
        stop="1 x ATR(14, 5-minute) below the entry close.",
        time_rules="No entry after 14:30; flat by 15:15.",
        risks="Catching a falling knife: news-driven drops do not revert. The live news gate matters here.")

    def session_signal(self, day, ctx):
        p = self.definition.p
        bars = [b for b in day if b is not None]
        pos = [k for k, b in enumerate(day) if b is not None]
        if len(bars) < max(p["first_bar"], p["atr_n"], p["rsi_n"]) + 1:
            return None
        vw = F.session_vwap(bars, lambda b: 0)
        a = F.atr(bars, p["atr_n"])
        r = F.rsi([b["c"] for b in bars], p["rsi_n"])
        for j, b in enumerate(bars):
            k = pos[j]
            if k < p["first_bar"] or None in (vw[j], a[j], r[j]):
                continue
            if k > bar_of(p["last_entry"]):
                break
            if b["c"] <= vw[j] - p["atr_below"] * a[j] and r[j] < p["rsi_below"]:
                return k, b["c"] - p["atr_stop"] * a[j], p["target_r"], "2 ATR under VWAP, RSI %.0f" % r[j], \
                    {"vwap": vw[j], "atr": a[j], "rsi": r[j]}
        return None


class GapAndGo(ORB15):
    DEFINITION = Definition(
        id="gap_and_go", version="1", name="Gap and go",
        hypothesis="A stock that opens at least 2 % above yesterday's close and holds the gap through the first "
                   "15 minutes continues higher when it breaks the opening range.",
        source="Day-trading gap continuation practice",
        kind="intraday", timeframe="intraday_5m", universe="NSE EQ stocks (Nifty 50 / Next 50 lists)",
        required_data=("5-minute OHLC", "previous session close"),
        params=(("gap_min_pct", 2.0), ("or_bars", 3), ("target_r", 2.0), ("last_entry", "11:00"), ("flat_by", "15:15")),
        entry="The session opened at least 2 % above the previous close, the 9:15-9:30 low stayed above the previous "
              "close, and a 5-minute bar closes above the 9:15-9:30 high by 11:00; enter at that close.",
        exit="Target 2R, else the close of the bar ending 15:15.",
        stop="The 9:15-9:30 low, rounded down to the tick grid.",
        time_rules="Entries only until 11:00; flat by 15:15.")

    def session_signal(self, day, ctx):
        p = self.definition.p
        n, prev = p["or_bars"], ctx.get("prev_close")
        if not prev or any(b is None for b in day[:n]):
            return None
        gap = (day[0]["o"] / prev - 1) * 100
        oh, ol = max(b["h"] for b in day[:n]), min(b["l"] for b in day[:n])
        if gap < p["gap_min_pct"] or ol <= prev:
            return None
        for k in range(n, min(bar_of(p["last_entry"]), len(day) - 1) + 1):
            b = day[k]
            if b is not None and b["c"] > oh:
                return k, ol, p["target_r"], "gap %+.1f %% held, range broken" % gap, {"gap_pct": gap}
        return None


# ---------------------------------------------------------------- research batch 2 (2026-11-10): published cross-sectional factors
# Defaults come from each source, fixed before any run on this data. research/PREREGISTRATION_BATCH2.md.


def _returns(c, i, n):
    """Daily simple returns ending at i, n of them (None if not enough history)."""
    if i < n:
        return None
    return [c[k] / c[k - 1] - 1 for k in range(i - n + 1, i + 1)]


def _std(xs):
    m = sum(xs) / len(xs)
    return (sum((x - m) ** 2 for x in xs) / (len(xs) - 1)) ** 0.5


class _MonthlyFactor(Strategy):
    """Shared rules: first session of each month, Nifty 50 above its 200-day, stocks above their own 200-day,
    the top `top` by score bought at the next open, sold at the next month's first open or a 3 x ATR(14) stop."""
    TREND_FILTER = True

    def prepare(self, bars, ctx):
        c = [b["c"] for b in bars]
        return {"c": c, "d": [b["d"] for b in bars], "ma200": F.sma(c, 200), "atr": F.atr(bars, 14)}

    def rebalance_dates(self, calendar):
        return first_sessions_of_month(calendar)

    def _eligible(self, i, f):
        p = self.definition.p
        if f["atr"][i] is None or f["ma200"][i] is None or i < max(p.get("lookback", 0), p.get("vol_n", 0)) + 1:
            return False
        return f["c"][i] > f["ma200"][i] if self.TREND_FILTER else True

    def _scores(self, d, snapshot, ctx):
        """-> [(score, symbol, i, bars, f)], higher is better."""
        raise NotImplementedError

    def select(self, d, snapshot, ctx):
        if not (ctx.get("market_up") or {}).get(d):
            return []
        p = self.definition.p
        ranked = sorted(self._scores(d, {s: v for s, v in snapshot.items() if self._eligible(v[0], v[2])}, ctx),
                        key=lambda x: (-x[0], x[1]))
        out = []
        for score, s, i, bars, f in ranked[:p["top"]]:
            sig = self._signal(s, bars, i, p["atr_stop"] * f["atr"][i], None, "%s, score %+.3f" % (self.definition.id, score),
                               {"score": score}, _regime(ctx, d))
            sig.instrument = s
            out.append(sig)
        return out

    def exit_plan(self, i, bars, f, ctx):
        return ExitPlan(self.definition.p["atr_stop"] * f["atr"][i])


class LowVolMomentum(_MonthlyFactor):
    DEFINITION = Definition(
        id="lowvol_momentum", version="1", name="Momentum among low-volatility stocks, monthly",
        hypothesis="Among the past year's winners, the least volatile keep outperforming with smaller crashes: momentum "
                   "and low volatility are separate rewarded factors in India.",
        source="NSE Nifty Alpha Low-Volatility 30 methodology; Agarwalla, Jacob and Varma, IIMA Indian factor data",
        kind="cross_sectional", timeframe="daily", universe="liquid200 (point in time)",
        required_data=("daily OHLC", "Nifty 50 close"),
        params=(("lookback", 252), ("skip", 21), ("winners_share", 0.3), ("vol_n", 252), ("top", 10), ("atr_stop", 3.0)),
        entry="First session of each month, Nifty 50 above its 200-day: of stocks above their 200-day, take the top 30 % by "
              "the return from 252 to 21 sessions ago, then the 10 with the lowest 252-day volatility; buy next open.",
        exit="Sell at the open of the next month's first session.", stop="3 x ATR(14) below the entry open.")

    def _scores(self, d, snapshot, ctx):
        p = self.definition.p
        mom = []
        for s, (i, bars, f) in snapshot.items():
            c = f["c"]
            mom.append((c[i - p["skip"]] / c[i - p["lookback"]] - 1, s, i, bars, f))
        mom.sort(key=lambda x: (-x[0], x[1]))
        winners = mom[:max(p["top"], int(len(mom) * p["winners_share"]))]
        return [(-_std(_returns(f["c"], i, p["vol_n"])), s, i, bars, f) for _, s, i, bars, f in winners]


class ResidualMomentum(_MonthlyFactor):
    DEFINITION = Definition(
        id="residual_momentum", version="1", name="Residual momentum, monthly",
        hypothesis="Momentum in the part of a stock's return the market does not explain persists, with smaller crashes "
                   "than total-return momentum.",
        source="Blitz, Huij and Martens (2011), Residual momentum, Journal of Empirical Finance",
        kind="cross_sectional", timeframe="daily", universe="liquid200 (point in time)",
        required_data=("daily OHLC", "Nifty 50 close"),
        params=(("lookback", 252), ("skip", 21), ("top", 10), ("atr_stop", 3.0)),
        entry="First session of each month, Nifty 50 above its 200-day: regress each stock's daily returns on the Nifty 50's "
              "over the past 252 sessions; rank stocks above their 200-day by the sum of residuals from 252 to 21 sessions ago "
              "divided by their standard deviation; buy the top 10 next open.",
        exit="Sell at the open of the next month's first session.", stop="3 x ATR(14) below the entry open.")

    def _scores(self, d, snapshot, ctx):
        p = self.definition.p
        idx = ctx.get("index_close") or {}
        out = []
        for s, (i, bars, f) in snapshot.items():
            days, c = f["d"], f["c"]
            xs, ys = [], []
            for k in range(i - p["lookback"] + 1, i + 1):
                a, b = idx.get(days[k - 1]), idx.get(days[k])
                if a and b:
                    xs.append(b / a - 1)
                    ys.append(c[k] / c[k - 1] - 1)
            if len(xs) < p["lookback"] * 0.8:
                continue
            mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
            vx = sum((x - mx) ** 2 for x in xs)
            beta = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / vx if vx > 0 else 0.0
            res = [y - my - beta * (x - mx) for x, y in zip(xs, ys)]
            window = res[:len(res) - p["skip"]]
            sd = _std(window)
            if sd > 0:
                out.append((sum(window) / sd, s, i, bars, f))
        return out


class LowVolatility(_MonthlyFactor):
    TREND_FILTER = False
    DEFINITION = Definition(
        id="low_volatility", version="1", name="Low volatility, monthly",
        hypothesis="The least volatile stocks earn as much as or more than the market with less risk (the low-volatility "
                   "anomaly), documented for Indian stocks.",
        source="NSE Nifty100 Low Volatility 30 methodology; Baker, Bradley and Wurgler (2011); IIMA Indian factor data",
        kind="cross_sectional", timeframe="daily", universe="liquid200 (point in time)",
        required_data=("daily OHLC", "Nifty 50 close"),
        params=(("vol_n", 252), ("top", 10), ("atr_stop", 3.0)),
        entry="First session of each month, Nifty 50 above its 200-day: buy the 10 stocks with the lowest standard deviation "
              "of daily returns over the past 252 sessions, next open.",
        exit="Sell at the open of the next month's first session.", stop="3 x ATR(14) below the entry open.")

    def _scores(self, d, snapshot, ctx):
        p = self.definition.p
        return [(-_std(_returns(f["c"], i, p["vol_n"])), s, i, bars, f) for s, (i, bars, f) in snapshot.items()]


class FrogInPan(_MonthlyFactor):
    DEFINITION = Definition(
        id="frog_in_pan", version="1", name="Frog-in-the-pan momentum, monthly",
        hypothesis="Winners whose gains came in many small steps are under-noticed and keep drifting; winners made by a few "
                   "jumps do not.",
        source="Da, Gurun and Warachka (2014), Frog in the pan: continuous information and momentum, Review of Financial Studies",
        kind="cross_sectional", timeframe="daily", universe="liquid200 (point in time)",
        required_data=("daily OHLC", "Nifty 50 close"),
        params=(("lookback", 252), ("skip", 21), ("winners_share", 0.3), ("top", 10), ("atr_stop", 3.0)),
        entry="First session of each month, Nifty 50 above its 200-day: of stocks above their 200-day, take the top 30 % by the "
              "return from 252 to 21 sessions ago, then the 10 with the most continuous path (lowest information discreteness: "
              "share of down days minus share of up days, for a winner); buy next open.",
        exit="Sell at the open of the next month's first session.", stop="3 x ATR(14) below the entry open.")

    def _scores(self, d, snapshot, ctx):
        p = self.definition.p
        mom = []
        for s, (i, bars, f) in snapshot.items():
            c = f["c"]
            mom.append((c[i - p["skip"]] / c[i - p["lookback"]] - 1, s, i, bars, f))
        mom.sort(key=lambda x: (-x[0], x[1]))
        winners = mom[:max(p["top"], int(len(mom) * p["winners_share"]))]
        out = []
        for ret, s, i, bars, f in winners:
            c = f["c"]
            r = [c[k] / c[k - 1] - 1 for k in range(i - p["lookback"] + 1, i - p["skip"] + 1)]
            n = len(r)
            disc = (1 if ret > 0 else -1) * (sum(x < 0 for x in r) / n - sum(x > 0 for x in r) / n)
            out.append((-disc, s, i, bars, f))
        return out



# ---------------------------------------------------------------- batch 4: the same rules, through validation for the first time

def _same_rules_v2(cls):
    """Version 2 with v1's exact rules (research/PREREGISTRATION_BATCH4.md). v1 was ported already rejected and only ever
    had reference runs, so it never reached validation or the holdout. Disclosure: chosen because its development
    revision passed; only the sealed holdout is an independent test."""
    import dataclasses
    d = dataclasses.replace(cls.DEFINITION, version="2",
                            risks="v2 = v1 rules, registered to go through validation and the holdout for the first time "
                                  "(research/PREREGISTRATION_BATCH4.md); selected after its development revision passed.")
    return type(cls.__name__ + "V2", (cls,), {"DEFINITION": d})


High52TrendV2 = _same_rules_v2(High52Trend)
Momentum12_1V2 = _same_rules_v2(Momentum12_1)


def _same_rules_v3(cls):
    """momentum_12_1 version 3 (research/PREREGISTRATION_BATCH5.md): v1 rules again. v2 failed validation only because no
    PBO grid had ever been registered for it (PBO could not be computed); protocol v21 registers one first."""
    import dataclasses
    d = dataclasses.replace(cls.DEFINITION, version="3",
                            risks="v3 = v1 rules, with a validation grid registered first (protocol v21, "
                                  "research/PREREGISTRATION_BATCH5.md); third look at the development period: only the "
                                  "holdout is independent.")
    return type(cls.__name__ + "V3", (cls,), {"DEFINITION": d})


Momentum12_1V3 = _same_rules_v3(Momentum12_1)

ALL = [*SETUPS.values(), *SETUPS_V2.values(), High52TrendV2, Momentum12_1V2, Momentum12_1V3, RSI2Trend, High52Trend, Momentum12_1, ORB15,
       TrendPullback, RVolBreakout, VolatilityExpansion, RSMomentum, SectorMomentum,
       VWAPReclaim, IntradayMeanReversion, GapAndGo,
       LowVolMomentum, ResidualMomentum, LowVolatility, FrogInPan]
