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


OPTIONS = [OptMonthlyCondor, OptWeeklyCondor, OptBullPutSpread, OptLongStraddleLowIV]
