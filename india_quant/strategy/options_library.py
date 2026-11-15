"""Index-options strategies (Phase 5): NIFTY and BANKNIFTY, defined risk only, end-of-day data.

Defined and committed before any of them was run (docs/OPTIONS.md). Strikes are placed by the
day's own at-the-money straddle price, so the distance scales with implied volatility. Signals
use the signal day's closes and the continuous futures series (shift-invariant features only).
"""

import math

from ..options.chain import weekdays_after
from ..options.sim import Leg, Structure
from . import features as F
from .base import Definition, Strategy

UNIVERSE = "NSE index options on NIFTY and BANKNIFTY, real listed contracts, strikes traded on the signal day"
DATA = ("NSE F&O bhavcopy OPTIDX daily OHLC and contracts", "NSE F&O bhavcopy FUTIDX daily OHLC")
TIME = "End-of-day research only: intraday option research is NOT TESTABLE on free data."


def next_expiry(chain, sym, d, entry_left, window, monthly):
    """The nearest expiry with entry_left - window .. entry_left weekdays to go, or None."""
    for e in (chain.monthlies(sym, d) if monthly else chain.expiries(sym, d)):
        if entry_left - window <= weekdays_after(d, e) <= entry_left:
            return e
    return None


class OptionStrategy(Strategy):
    MONTHLY = True
    WINDOW = 5

    def prepare(self, bars, ctx):
        return {}

    def _spread_legs(self, chain, sym, d, e, kind, short_target, wing_target, min_contracts):
        short = chain.pick(sym, d, e, kind, short_target, min_contracts)
        wing = chain.pick(sym, d, e, kind, wing_target, min_contracts)
        if short is None or wing is None:
            return None
        if (kind == "CE" and wing <= short) or (kind == "PE" and wing >= short):
            return None
        return [Leg(short, kind, -1), Leg(wing, kind, 1)]


class _Condor(OptionStrategy):
    def structure_at(self, i, bars, f, chain, sym, ctx):
        p = self.definition.p
        d = bars[i]["d"]
        e = next_expiry(chain, sym, d, p["entry_left"], self.WINDOW, self.MONTHLY)
        if e is None:
            return None
        atm = chain.straddle(sym, d, e, p["min_contracts"])
        if atm is None:
            return None
        _, s, fwd = atm
        calls = self._spread_legs(chain, sym, d, e, "CE", fwd + p["short_mult"] * s, fwd + p["wing_mult"] * s,
                                  p["min_contracts"])
        puts = self._spread_legs(chain, sym, d, e, "PE", fwd - p["short_mult"] * s, fwd - p["wing_mult"] * s,
                                 p["min_contracts"])
        if not calls or not puts:
            return None
        return Structure("iron_condor", e, calls + puts, fwd, p["exit_left"], "straddle %.1f on forward %.1f" % (s, fwd),
                         p.get("profit_take"), p.get("stop_mult"))


class OptMonthlyCondor(_Condor):
    MONTHLY = True
    WINDOW = 5
    DEFINITION = Definition(
        id="opt_monthly_condor", version="1", name="Monthly iron condor",
        hypothesis="Index options are priced above the volatility that follows (the variance risk premium), so "
                   "selling out-of-the-money options earns a premium; wings cap the loss.",
        source="Coval and Shumway, 'Expected Option Returns', Journal of Finance (2001); Carr and Wu, 'Variance Risk "
               "Premiums', Review of Financial Studies (2009)",
        kind="options", timeframe="daily", universe=UNIVERSE, required_data=DATA,
        params=(("entry_left", 20), ("exit_left", 1), ("short_mult", 1.0), ("wing_mult", 1.5), ("profit_take", 0.5),
                ("stop_mult", 2.0), ("min_contracts", 100)),
        entry="First session with 15 to 20 weekdays to the monthly expiry: sell the call and put nearest forward +/- 1.0 "
              "x the ATM straddle, buy those nearest +/- 1.5 x it, all traded at least 100 contracts that day; next open.",
        exit="At a close with profit of at least half the credit, next open; else the close of the session with 1 "
             "weekday to expiry.",
        stop="At a close with a loss of at least 2 x the credit, next open. The wings cap the loss.",
        time_rules=TIME, direction="short_vol")


class OptWeeklyCondor(_Condor):
    MONTHLY = False
    WINDOW = 2
    DEFINITION = Definition(
        id="opt_weekly_condor", version="1", name="Weekly iron condor",
        hypothesis="The variance risk premium is largest in the shortest options, where time decay is fastest.",
        source="Coval and Shumway (2001); Carr and Wu (2009); short-dated evidence: Andersen, Fusari and Todorov, "
               "'Short-Term Market Risks Implied by Weekly Options', Journal of Finance (2017)",
        kind="options", timeframe="daily", universe=UNIVERSE, required_data=DATA,
        params=(("entry_left", 5), ("exit_left", 1), ("short_mult", 1.0), ("wing_mult", 1.5), ("min_contracts", 100)),
        entry="First session with 3 to 5 weekdays to the nearest expiry: sell the call and put nearest forward +/- 1.0 x "
              "the ATM straddle, buy those nearest +/- 1.5 x it, all traded at least 100 contracts that day; next open.",
        exit="The close of the session with 1 weekday to expiry.",
        stop="None before the exit: the wings cap the loss.",
        time_rules=TIME, direction="short_vol")


class OptBullPutSpread(OptionStrategy):
    MONTHLY = True
    WINDOW = 5
    DEFINITION = Definition(
        id="opt_bull_put_spread", version="1", name="Monthly bull put spread in an uptrend",
        hypothesis="Put options are the most overpriced part of the index surface (crash insurance demand); selling "
                   "them only above the long trend avoids the worst periods.",
        source="Whaley, 'Return and Risk of CBOE Buy Write Monthly Index', Journal of Derivatives (2002); Bondarenko, "
               "'Why Are Put Options So Expensive?' (2014)",
        kind="options", timeframe="daily", universe=UNIVERSE, required_data=DATA,
        params=(("ma_long", 200), ("entry_left", 20), ("exit_left", 1), ("short_mult", 1.0), ("wing_mult", 1.5),
                ("profit_take", 0.5), ("stop_mult", 2.0), ("min_contracts", 100)),
        entry="First session with 15 to 20 weekdays to the monthly expiry and the future above its 200-day average: "
              "sell the put nearest forward - 1.0 x the ATM straddle, buy the one nearest - 1.5 x it; next open.",
        exit="At a close with profit of at least half the credit, next open; else the close of the session with 1 "
             "weekday to expiry.",
        stop="At a close with a loss of at least 2 x the credit, next open. The long put caps the loss.",
        time_rules=TIME, direction="short_put")

    def prepare(self, bars, ctx):
        c = [b["c"] for b in bars]
        return {"c": c, "ma": F.sma(c, self.definition.p["ma_long"])}

    def structure_at(self, i, bars, f, chain, sym, ctx):
        p = self.definition.p
        if f["ma"][i] is None or f["c"][i] <= f["ma"][i]:
            return None
        d = bars[i]["d"]
        e = next_expiry(chain, sym, d, p["entry_left"], self.WINDOW, True)
        if e is None:
            return None
        atm = chain.straddle(sym, d, e, p["min_contracts"])
        if atm is None:
            return None
        _, s, fwd = atm
        legs = self._spread_legs(chain, sym, d, e, "PE", fwd - p["short_mult"] * s, fwd - p["wing_mult"] * s,
                                 p["min_contracts"])
        if not legs:
            return None
        return Structure("bull_put_spread", e, legs, fwd, p["exit_left"], "future above its 200-day; straddle %.1f" % s,
                         p["profit_take"], p["stop_mult"])


class OptLongStraddleLowIV(OptionStrategy):
    MONTHLY = True
    WINDOW = 5
    DEFINITION = Definition(
        id="opt_straddle_low_iv", version="1", name="Long straddle when implied is under realised volatility",
        hypothesis="Implied volatility that falls below recent realised volatility is too low; volatility mean-reverts "
                   "and the straddle gains.",
        source="Goyal and Saretto, 'Cross-Section of Option Returns and Volatility', Journal of Financial Economics "
               "(2009), applied through time; implied volatility from Brenner and Subrahmanyam's approximation (1988)",
        kind="options", timeframe="daily", universe=UNIVERSE, required_data=DATA,
        params=(("rv_n", 20), ("ratio_below", 1.0), ("entry_left", 20), ("exit_left", 5), ("min_contracts", 100)),
        entry="First session with 15 to 20 weekdays to the monthly expiry and straddle / (0.8 x forward x sqrt(T)) under "
              "1.0 x the 20-session realised volatility: buy the ATM call and put; next open.",
        exit="The close of the session with 5 weekdays to expiry.",
        stop="None: the debit is the largest loss.",
        time_rules=TIME, direction="long_vol")

    def prepare(self, bars, ctx):
        n = self.definition.p["rv_n"]
        rets = [None] + [(bars[k]["c"] - bars[k - 1]["c"]) / bars[k - 1]["raw_c"] for k in range(1, len(bars))]
        rv = [None] * len(bars)
        for k in range(n, len(bars)):
            w = rets[k - n + 1:k + 1]
            m = sum(w) / n
            rv[k] = math.sqrt(sum((x - m) ** 2 for x in w) / (n - 1)) * math.sqrt(248)
        return {"rv": rv}

    def structure_at(self, i, bars, f, chain, sym, ctx):
        p = self.definition.p
        d = bars[i]["d"]
        if f["rv"][i] is None:
            return None
        e = next_expiry(chain, sym, d, p["entry_left"], self.WINDOW, True)
        if e is None:
            return None
        atm = chain.straddle(sym, d, e, p["min_contracts"])
        if atm is None:
            return None
        k, s, fwd = atm
        t = max((e - d).days, 1) / 365.0
        iv = s / (0.8 * fwd * math.sqrt(t))
        if iv >= p["ratio_below"] * f["rv"][i]:
            return None
        return Structure("long_straddle", e, [Leg(k, "CE", 1), Leg(k, "PE", 1)], fwd, p["exit_left"],
                         "implied %.1f %% vs realised %.1f %%" % (iv * 100, f["rv"][i] * 100))


# ---------------------------------------------------------------- closing the directive's gaps (protocol v7)

class _Directional(OptionStrategy):
    """Buys the at-the-money option in the signal's direction; a debit is the largest loss, so no stop."""

    def direction_at(self, i, bars, f):
        raise NotImplementedError

    def _legs(self, chain, sym, d, e, kind, k, s, fwd, p):
        return [Leg(k, kind, 1)]

    def structure_at(self, i, bars, f, chain, sym, ctx):
        p = self.definition.p
        up = self.direction_at(i, bars, f)
        if up is None:
            return None
        d = bars[i]["d"]
        e = next_expiry(chain, sym, d, p["entry_left"], self.WINDOW, self.MONTHLY)
        if e is None:
            return None
        atm = chain.straddle(sym, d, e, p["min_contracts"])
        if atm is None:
            return None
        k, s, fwd = atm
        legs = self._legs(chain, sym, d, e, "CE" if up else "PE", k, s, fwd, p)
        if not legs:
            return None
        return Structure(self.LABELS[0 if up else 1], e, legs, fwd, p["exit_left"],
                         "%s; straddle %.1f" % ("up" if up else "down", s))


class _Tsmom(_Directional):
    MONTHLY = True
    WINDOW = 5

    def prepare(self, bars, ctx):
        return {"c": [b["c"] for b in bars]}

    def direction_at(self, i, bars, f):
        n = self.definition.p["lookback"]
        if i < n or f["c"][i] == f["c"][i - n]:
            return None
        return f["c"][i] > f["c"][i - n]


class OptTsmomLongOption(_Tsmom):
    LABELS = ("long_call", "long_put")
    DEFINITION = Definition(
        id="opt_tsmom_long_option", version="1", name="Monthly long call or put in the year's direction",
        hypothesis="An index that rose over the past year tends to keep rising; buying the option instead of the future "
                   "caps the loss at the premium, if the premium does not cost more than the convexity is worth.",
        source="Moskowitz, Ooi and Pedersen (2012) for the signal; Coval and Shumway (2001) on what long options earn",
        kind="options", timeframe="daily", universe=UNIVERSE, required_data=DATA,
        params=(("lookback", 252), ("entry_left", 20), ("exit_left", 5), ("min_contracts", 100)),
        entry="First session with 15 to 20 weekdays to the monthly expiry: the at-the-money call if the future is higher "
              "than 252 sessions ago, the at-the-money put if lower, traded at least 100 contracts that day; next open.",
        exit="The close of the session with 5 weekdays to expiry.",
        stop="None: the premium is the largest loss.",
        time_rules=TIME, direction="long_short")


class OptTsmomDebitSpread(_Tsmom):
    LABELS = ("bull_call_spread", "bear_put_spread")
    DEFINITION = Definition(
        id="opt_tsmom_debit_spread", version="1", name="Monthly debit spread in the year's direction",
        hypothesis="The same direction as the long option, with a sold option paying for part of the premium: the skew "
                   "and time decay of the sold leg offset what the bought leg gives up.",
        source="Moskowitz, Ooi and Pedersen (2012) for the signal; Coval and Shumway (2001) on what long options earn",
        kind="options", timeframe="daily", universe=UNIVERSE, required_data=DATA,
        params=(("lookback", 252), ("short_mult", 1.0), ("entry_left", 20), ("exit_left", 5), ("min_contracts", 100)),
        entry="First session with 15 to 20 weekdays to the monthly expiry: up over 252 sessions, buy the at-the-money "
              "call and sell the call nearest forward + 1.0 x the straddle; down, the same in puts below; all traded at "
              "least 100 contracts that day; next open.",
        exit="The close of the session with 5 weekdays to expiry.",
        stop="None: the debit is the largest loss.",
        time_rules=TIME, direction="long_short")

    def _legs(self, chain, sym, d, e, kind, k, s, fwd, p):
        sign = 1 if kind == "CE" else -1
        sold = chain.pick(sym, d, e, kind, fwd + sign * p["short_mult"] * s, p["min_contracts"])
        if sold is None or (sold - k) * sign <= 0:
            return None
        return [Leg(k, kind, 1), Leg(sold, kind, -1)]


class OptBreakoutLongWeekly(_Directional):
    MONTHLY = False
    WINDOW = 2
    LABELS = ("long_call", "long_put")
    DEFINITION = Definition(
        id="opt_breakout_long_weekly", version="1", name="Short-dated long call or put on a channel breakout",
        hypothesis="A close beyond a month's range is followed by a move large enough, within days, to pay for a "
                   "short-dated at-the-money option.",
        source="Richard Donchian's channel rule, as in Curtis Faith, 'Way of the Turtle' (2007); the option form is "
               "this project's own",
        kind="options", timeframe="daily", universe=UNIVERSE, required_data=DATA,
        params=(("channel", 20), ("entry_left", 5), ("exit_left", 1), ("min_contracts", 100)),
        entry="With 3 to 5 weekdays to the nearest expiry: the at-the-money call when the future closes above its highest "
              "close of the previous 20 sessions, the put when below the lowest; next open.",
        exit="The close of the session with 1 weekday to expiry.",
        stop="None: the premium is the largest loss.",
        time_rules=TIME, direction="long_short")

    def prepare(self, bars, ctx):
        c, n = [b["c"] for b in bars], self.definition.p["channel"]
        return {"c": c, "hi": F.highest(c, n, include_current=False), "lo": F.lowest(c, n, include_current=False)}

    def direction_at(self, i, bars, f):
        if f["hi"][i] is None or f["lo"][i] is None:
            return None
        return True if f["c"][i] > f["hi"][i] else (False if f["c"][i] < f["lo"][i] else None)


class OptExpiryDayCondor(_Condor):
    MONTHLY = False
    WINDOW = 0
    DEFINITION = Definition(
        id="opt_expiry_day_condor", version="1", name="Expiry-day iron condor",
        hypothesis="Time decay is steepest on the last day, so options sold at that open and bought back at that close "
                   "earn the most premium for the time held; the wings cap the loss.",
        source="Andersen, Fusari and Todorov (2017) on the pricing of the shortest options; Coval and Shumway (2001)",
        kind="options", timeframe="daily", universe=UNIVERSE, required_data=DATA,
        params=(("entry_left", 1), ("exit_left", 0), ("short_mult", 1.0), ("wing_mult", 1.5), ("min_contracts", 100)),
        entry="On the session with 1 weekday to the nearest expiry: choose the call and put nearest forward +/- 1.0 x the "
              "straddle to sell, and those nearest +/- 1.5 x it to buy, all traded at least 100 contracts that day; "
              "next open, the expiry session.",
        exit="The close of the expiry session, before settlement.",
        stop="None before the exit: the wings cap the loss.",
        time_rules=TIME, direction="short_vol")


class OptExpiryStraddle(OptionStrategy):
    MONTHLY = False
    WINDOW = 0
    DEFINITION = Definition(
        id="opt_expiry_straddle", version="1", name="Expiry-day long straddle",
        hypothesis="The other side of the expiry-day condor: the last day's option sellers crowd the trade and "
                   "underprice large moves, so a bought straddle gains from the day's realised range.",
        source="Andersen, Fusari and Todorov (2017); the opposite side is tested because the expiry-day condor could "
               "lose for the same reason this would win",
        kind="options", timeframe="daily", universe=UNIVERSE, required_data=DATA,
        params=(("entry_left", 1), ("exit_left", 0), ("otm_mult", 0.0), ("min_contracts", 100)),
        entry="On the session with 1 weekday to the nearest expiry: buy the at-the-money call and put, traded at least 100 "
              "contracts that day; next open, the expiry session.",
        exit="The close of the expiry session, before settlement.",
        stop="None: the debit is the largest loss.",
        time_rules=TIME, direction="long_vol")

    def structure_at(self, i, bars, f, chain, sym, ctx):
        p = self.definition.p
        d = bars[i]["d"]
        e = next_expiry(chain, sym, d, p["entry_left"], self.WINDOW, self.MONTHLY)
        if e is None:
            return None
        atm = chain.straddle(sym, d, e, p["min_contracts"])
        if atm is None:
            return None
        k, s, fwd = atm
        if p["otm_mult"] == 0:
            legs = [Leg(k, "CE", 1), Leg(k, "PE", 1)]
        else:
            ce = chain.pick(sym, d, e, "CE", fwd + p["otm_mult"] * s, p["min_contracts"])
            pe = chain.pick(sym, d, e, "PE", fwd - p["otm_mult"] * s, p["min_contracts"])
            if ce is None or pe is None:
                return None
            legs = [Leg(ce, "CE", 1), Leg(pe, "PE", 1)]
        return Structure("long_straddle", e, legs, fwd, p["exit_left"], "straddle %.1f on forward %.1f" % (s, fwd))



class OptBullPutSpreadV2(OptBullPutSpread):
    """Version 2 (research/PREREGISTRATION_BATCH3.md): the SAME rules as v1, pre-registered as a new version so that it
    can go through development and validation from RESEARCH. v1 failed validation on PBO (E00027); its data revision
    (E00261, corrected expiry dates) passed every check, but a revision never moves a status. Disclosure: the
    development period has been seen by v1 and its revision, so only the sealed holdout can give an independent test."""
    import dataclasses as _dc
    DEFINITION = _dc.replace(
        OptBullPutSpread.DEFINITION, version="2",
        risks="v2 = v1 rules re-registered after v1's revision passed; development data already seen (selection risk); "
              "pre-registered in research/PREREGISTRATION_BATCH3.md before any v2 run.")
    del _dc

OPTIONS = [OptMonthlyCondor, OptWeeklyCondor, OptBullPutSpread, OptBullPutSpreadV2, OptLongStraddleLowIV, OptTsmomLongOption,
           OptTsmomDebitSpread, OptBreakoutLongWeekly, OptExpiryDayCondor, OptExpiryStraddle]
