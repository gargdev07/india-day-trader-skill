"""Index-futures strategies (Phase 4): NIFTY, BANKNIFTY, FINNIFTY, MIDCPNIFTY monthly futures.

Defined and committed before any of them was run (docs/FUTURES.md). They trade the continuous
back-adjusted series of india_quant.futures.series, whose absolute level depends on later rolls.
So every rule here uses only features a constant shift of the past cannot change: point
differences, moving-average comparisons, RSI, ATR, highest / lowest comparisons and the calendar.
tests/test_futures.py checks this by rebuilding the series on truncated data.

Futures hooks differ from the cash ones in one way: exit_plan receives the direction (+1 / -1).
"""

import datetime as _dt

from . import features as F
from .base import Definition, ExitPlan, Signal, Strategy

UNIVERSE = "NSE index futures, near month, rolled 3 weekdays before expiry: NIFTY, BANKNIFTY, FINNIFTY, MIDCPNIFTY"
DATA = ("NSE F&O bhavcopy FUTIDX daily OHLC",)


class FuturesStrategy(Strategy):
    def _sig(self, bars, i, direction, stop_distance, reason, features):
        d = self.definition
        return Signal(d.id, d.version, None, bars[i]["d"], direction, bars[i]["c"], stop_distance,
                      d.p.get("target_r"), reason, features, None,
                      bars[i + 1]["d"] if i + 1 < len(bars) else None)


def _first_session_flags(bars):
    out, seen = [], set()
    for b in bars:
        k = (b["d"].year, b["d"].month)
        out.append(k not in seen)
        seen.add(k)
    return out


class FutTSMOM(FuturesStrategy):
    DEFINITION = Definition(
        id="fut_tsmom", version="1", name="Index futures time-series momentum",
        hypothesis="An index that rose over the past year tends to keep rising over the next month, and one that "
                   "fell keeps falling (trend persistence from slow-moving information and flows).",
        source="Moskowitz, Ooi and Pedersen, 'Time Series Momentum', Journal of Financial Economics (2012)",
        kind="futures", timeframe="daily", universe=UNIVERSE, required_data=DATA,
        params=(("lookback", 252), ("atr_n", 20), ("atr_stop", 3.0)),
        entry="On the first session of each month: long if the series is higher than `lookback` sessions ago, "
              "short if lower; enter at the next open.",
        exit="At the open after the next month's first session (the next rebalance), or the stop.",
        stop="3 x ATR(20) from the entry open.",
        direction="long_short")

    def prepare(self, bars, ctx):
        return {"c": [b["c"] for b in bars], "atr": F.atr(bars, self.definition.p["atr_n"]),
                "first": _first_session_flags(bars)}

    def signal_at(self, i, bars, f, ctx):
        p = self.definition.p
        n = p["lookback"]
        if not f["first"][i] or i < n or f["atr"][i] is None:
            return None
        move = f["c"][i] - f["c"][i - n]
        if move == 0:
            return None
        return self._sig(bars, i, "long" if move > 0 else "short", p["atr_stop"] * f["atr"][i],
                         "%d-session move %+.0f points" % (n, move), {"move_points": move})

    def exit_plan(self, i, bars, f, ctx, direction):
        first = f["first"]
        return ExitPlan(self.definition.p["atr_stop"] * f["atr"][i],
                        exit_fn=lambda j: j > i and first[j])


class FutDonchian(FuturesStrategy):
    DEFINITION = Definition(
        id="fut_donchian", version="1", name="Index futures channel breakout",
        hypothesis="A close beyond the range of the past months starts a trend more often than chance; riding it "
                   "with a shorter opposite channel as the exit captures the trend's middle.",
        source="Richard Donchian's channel rule as used by the Turtle traders (Curtis Faith, 'Way of the Turtle', "
               "2007, System 2: 55-day entry, 20-day exit)",
        kind="futures", timeframe="daily", universe=UNIVERSE, required_data=DATA,
        params=(("entry_n", 55), ("exit_n", 20), ("atr_n", 20), ("atr_stop", 2.0)),
        entry="Long when the close is above the highest close of the previous 55 sessions; short when below the "
              "lowest; enter at the next open.",
        exit="Long: the first close below the lowest close of the previous 20 sessions; short: above the highest; "
             "out at the next open.",
        stop="2 x ATR(20) from the entry open.",
        direction="long_short")

    def prepare(self, bars, ctx):
        p = self.definition.p
        c = [b["c"] for b in bars]
        return {"c": c, "hi_in": F.highest(c, p["entry_n"], include_current=False),
                "lo_in": F.lowest(c, p["entry_n"], include_current=False),
                "hi_out": F.highest(c, p["exit_n"], include_current=False),
                "lo_out": F.lowest(c, p["exit_n"], include_current=False), "atr": F.atr(bars, p["atr_n"])}

    def signal_at(self, i, bars, f, ctx):
        p = self.definition.p
        if None in (f["hi_in"][i], f["lo_in"][i], f["atr"][i]):
            return None
        if f["c"][i] > f["hi_in"][i]:
            return self._sig(bars, i, "long", p["atr_stop"] * f["atr"][i], "close above the 55-session high", {})
        if f["c"][i] < f["lo_in"][i]:
            return self._sig(bars, i, "short", p["atr_stop"] * f["atr"][i], "close below the 55-session low", {})
        return None

    def exit_plan(self, i, bars, f, ctx, direction):
        c, lo, hi = f["c"], f["lo_out"], f["hi_out"]
        if direction > 0:
            fn = lambda j: lo[j] is not None and c[j] < lo[j]  # noqa: E731
        else:
            fn = lambda j: hi[j] is not None and c[j] > hi[j]  # noqa: E731
        return ExitPlan(self.definition.p["atr_stop"] * f["atr"][i], exit_fn=fn)


class FutRSI2(FuturesStrategy):
    DEFINITION = Definition(
        id="fut_rsi2", version="1", name="Index futures RSI(2) reversion with the trend",
        hypothesis="Short, sharp moves against the long trend in a broad index tend to reverse within days.",
        source="Larry Connors and Cesar Alvarez, 'Short Term Trading Strategies That Work' (2008); the short side "
               "is the symmetric rule",
        kind="futures", timeframe="daily", universe=UNIVERSE, required_data=DATA,
        params=(("ma_long", 200), ("rsi_below", 10.0), ("exit_ma", 5), ("atr_n", 14), ("atr_stop", 2.5),
                ("max_bars", 10)),
        entry="Long: close above its 200-day average and RSI(2) under 10. Short: close below the 200-day average "
              "and RSI(2) over 90. Enter at the next open.",
        exit="Long: the first close above the 5-day average; short: below it; out at the next open. Else the close "
             "of the 10th session.",
        stop="2.5 x ATR(14) from the entry open.",
        direction="long_short")

    def prepare(self, bars, ctx):
        p = self.definition.p
        c = [b["c"] for b in bars]
        return {"c": c, "ma": F.sma(c, p["ma_long"]), "rsi": F.rsi(c, 2), "exit_ma": F.sma(c, p["exit_ma"]),
                "atr": F.atr(bars, p["atr_n"])}

    def signal_at(self, i, bars, f, ctx):
        p = self.definition.p
        if None in (f["ma"][i], f["rsi"][i], f["atr"][i]):
            return None
        if f["c"][i] > f["ma"][i] and f["rsi"][i] < p["rsi_below"]:
            return self._sig(bars, i, "long", p["atr_stop"] * f["atr"][i], "RSI(2) %.1f above the 200-day" %
                             f["rsi"][i], {"rsi2": f["rsi"][i]})
        if f["c"][i] < f["ma"][i] and f["rsi"][i] > 100 - p["rsi_below"]:
            return self._sig(bars, i, "short", p["atr_stop"] * f["atr"][i], "RSI(2) %.1f below the 200-day" %
                             f["rsi"][i], {"rsi2": f["rsi"][i]})
        return None

    def exit_plan(self, i, bars, f, ctx, direction):
        c, m = f["c"], f["exit_ma"]
        p = self.definition.p
        if direction > 0:
            fn = lambda j: m[j] is not None and c[j] > m[j]  # noqa: E731
        else:
            fn = lambda j: m[j] is not None and c[j] < m[j]  # noqa: E731
        return ExitPlan(p["atr_stop"] * f["atr"][i], exit_fn=fn, max_bars=p["max_bars"])


def weekdays_left_in_month(d):
    """Weekdays after d in d's month (holidays not counted out: the rule is a calendar rule)."""
    n, x = 0, d + _dt.timedelta(days=1)
    while x.month == d.month:
        if x.weekday() < 5:
            n += 1
        x += _dt.timedelta(days=1)
    return n


class FutTurnOfMonth(FuturesStrategy):
    DEFINITION = Definition(
        id="fut_turn_of_month", version="1", name="Index futures turn of the month",
        hypothesis="Index returns concentrate around the turn of the month (salary, pension and fund inflows).",
        source="Lakonishok and Smidt, 'Are Seasonal Anomalies Real?', Review of Financial Studies (1988); "
               "Ariel (1987)",
        kind="futures", timeframe="daily", universe=UNIVERSE, required_data=DATA,
        params=(("days_before", 3), ("days_after", 3), ("atr_n", 14), ("atr_stop", 2.0)),
        entry="Long only: on the session with exactly 3 weekdays left in the month, buy at the next open (the "
              "third-last weekday).",
        exit="The close of the 6th session held (3 before the month end and 3 after, by sessions), or the stop.",
        stop="2 x ATR(14) below the entry open.",
        direction="long")

    def prepare(self, bars, ctx):
        return {"atr": F.atr(bars, self.definition.p["atr_n"])}

    def signal_at(self, i, bars, f, ctx):
        p = self.definition.p
        if f["atr"][i] is None or weekdays_left_in_month(bars[i]["d"]) != p["days_before"]:
            return None
        return self._sig(bars, i, "long", p["atr_stop"] * f["atr"][i], "turn of the month", {})

    def exit_plan(self, i, bars, f, ctx, direction):
        p = self.definition.p
        return ExitPlan(p["atr_stop"] * f["atr"][i], max_bars=p["days_before"] + p["days_after"])


FUTURES = [FutTSMOM, FutDonchian, FutRSI2, FutTurnOfMonth]
