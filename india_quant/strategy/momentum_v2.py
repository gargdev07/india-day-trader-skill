"""Momentum v2, as a portfolio (fix plan B9): exactly the rules frozen in research/PREREGISTRATION_MOMENTUM_V2.md
(E00336, scored under protocol v22). Four families, each a NEW strategy id at version 1; the 12 variants of each are
the protocol grid (top N x weighting x regime filter), the base being top 15, equal weight, no regime filter.

Shared rules (the pre-registration's sections "The rules, frozen" and "The unit of R"):
  * rebalance on the first NSE session of each month; scores use closes up to that session's signal bar;
  * every liquid200 member with enough history is ranked (the research runner passes members only); none is filled in;
  * the top N are held; a name still in the top N at the next rebalance is KEPT (one trade, no round trip), a name
    that left is sold at the first tradable open after the rebalance decision, and new names are bought after that decision;
  * regime filter (a variant): when the Nifty 50 closes at or below its 200-day average on the rebalance session, no
    name is bought that month and every held name is sold at the open;
  * NO per-name stop: nothing is sold between rebalances by the rules;
  * a name still held when a period's data ends is closed at its last close ("data ended"), not dropped (decided
    19 Nov 2026 before any run: these holdings last months, and dropping them would bias every period's result);
  * 1 R = 10 % of the entry value (nominal, never a stop), so R gates measure returns on a fixed scale;
  * weights (equal or 1 / 63-session volatility, normalised) are recorded on every signal for the portfolio scoring
    (fix plan B1); a trade's R does not depend on its weight.
"""

from .base import Definition, ExitPlan, Strategy

NOMINAL_RISK = 0.10
VOL_WEIGHT_N = 63


def _first_sessions(calendar):
    out, seen = [], set()
    for d in calendar:
        if (d.year, d.month) not in seen:
            seen.add((d.year, d.month))
            out.append(d)
    return out


def _std(xs):
    m = sum(xs) / len(xs)
    return (sum((x - m) ** 2 for x in xs) / (len(xs) - 1)) ** 0.5


def _rets(c, i, n):
    if i < n:
        return None
    return [c[k] / c[k - 1] - 1 for k in range(i - n + 1, i + 1)]


class _MomentumV2(Strategy):
    HOLD_WHILE_SELECTED = True
    PARAMS = (("lookback", 252), ("skip", 21), ("top", 15), ("weighting", "equal"), ("regime_filter", False))

    def prepare(self, bars, ctx):
        return {"c": [b["c"] for b in bars], "h": [b["h"] for b in bars], "d": [b["d"] for b in bars]}

    def rebalance_dates(self, calendar):
        return _first_sessions(calendar)

    def _score(self, i, f, ctx):
        raise NotImplementedError

    def select(self, d, snapshot, ctx):
        p = self.definition.p
        if p["regime_filter"] and not (ctx.get("market_up") or {}).get(d):
            return []
        ranked = []
        for s, (i, bars, f) in snapshot.items():
            if i < p["lookback"]:
                continue
            sc = self._score(i, f, ctx)
            if sc is not None:
                ranked.append((sc, s, i, bars, f))
        ranked.sort(key=lambda x: (-x[0], x[1]))
        top = ranked[:p["top"]]
        if p["weighting"] == "inverse_vol":
            inv = []
            for _, s, i, bars, f in top:
                r = _rets(f["c"], i, VOL_WEIGHT_N)
                sd = _std(r) if r else None
                inv.append(1.0 / sd if sd else 0.0)
            tot = sum(inv) or 1.0
            weights = [w / tot for w in inv]
        else:
            weights = [1.0 / len(top)] * len(top) if top else []
        out = []
        for (score, s, i, bars, f), w in zip(top, weights):
            sig = self._signal(s, bars, i, NOMINAL_RISK * bars[i]["c"], None, "%s, score %+.4f" % (self.definition.id, score),
                               {"score": score, "weight": round(w, 6)}, None)
            sig.instrument = s
            out.append(sig)
        return out

    def exit_plan(self, i, bars, f, ctx):
        # no stop: the 10 % is only the unit of R (the simulator never stops a position out with it)
        return ExitPlan(NOMINAL_RISK * bars[i]["c"], stop_active=False, nominal_risk_pct=NOMINAL_RISK)


def _definition(id_, name, entry, source):
    return Definition(
        id=id_, version="1", name=name,
        hypothesis="Momentum held as a monthly portfolio, without per-name stops, beats the liquid universe after costs "
                   "(fix plan B9; research/PREREGISTRATION_MOMENTUM_V2.md, E00336).",
        source=source, kind="cross_sectional", timeframe="daily", universe="liquid200 (point in time)",
        required_data=("daily OHLC", "Nifty 50 close"), params=_MomentumV2.PARAMS,
        entry=entry + " First session of each month; the top 15 (variants 10 / 20) held, kept while still in the top N; "
                      "bought at the next open.",
        exit="Sold at the open of the first rebalance at which it is no longer in the top N (regime filter variant: every "
             "name sold when the Nifty 50 is at or below its 200-day).",
        stop="None. 1 R = 10 % of the entry value, a unit only.",
        risks="Pre-registered 2026-11-18 (E00336); the holdout year was seen by momentum_12_1@1 and counts as secondary.")


class Mom2Plain(_MomentumV2):
    DEFINITION = _definition("mom2_plain", "Momentum v2: 12-1 return", "Rank by the return from 252 to 21 sessions ago.",
                             "Jegadeesh and Titman (1993)")

    def _score(self, i, f, ctx):
        p = self.definition.p
        c = f["c"]
        return c[i - p["skip"]] / c[i - p["lookback"]] - 1 if c[i - p["lookback"]] else None


class Mom2High52(_MomentumV2):
    DEFINITION = _definition("mom2_high52", "Momentum v2: 52-week-high proximity",
                             "Rank by the close divided by the highest high of the last 252 sessions.",
                             "George and Hwang (2004), The 52-week high and momentum investing")

    def _score(self, i, f, ctx):
        hi = max(f["h"][i - self.definition.p["lookback"] + 1: i + 1])
        return f["c"][i] / hi if hi else None


class Mom2LowVol(_MomentumV2):
    DEFINITION = _definition("mom2_lowvol", "Momentum v2: volatility-adjusted 12-1",
                             "Rank by the 12-1 return divided by the standard deviation of daily returns over 252 sessions.",
                             "Barroso and Santa-Clara (2015); NSE Nifty200 Momentum 30 methodology")

    def _score(self, i, f, ctx):
        p = self.definition.p
        c = f["c"]
        r = _rets(c, i, p["lookback"])
        sd = _std(r) if r else None
        if not sd or not c[i - p["lookback"]]:
            return None
        return (c[i - p["skip"]] / c[i - p["lookback"]] - 1) / sd


class Mom2Residual(_MomentumV2):
    DEFINITION = _definition("mom2_residual", "Momentum v2: residual 12-1",
                             "Rank by the sum of residuals from 252 to 21 sessions back, from a regression of daily returns "
                             "on the Nifty 50's over 252 sessions, divided by their standard deviation.",
                             "Blitz, Huij and Martens (2011), Residual momentum")
    MIN_PAIRS = 202

    def _score(self, i, f, ctx):
        p = self.definition.p
        idx = ctx.get("index_close") or {}
        days, c = f["d"], f["c"]
        xs, ys = [], []
        for k in range(i - p["lookback"] + 1, i + 1):
            a, b = idx.get(days[k - 1]), idx.get(days[k])
            if a and b and c[k - 1]:
                xs.append(b / a - 1)
                ys.append(c[k] / c[k - 1] - 1)
        if len(xs) < self.MIN_PAIRS:
            return None
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        vx = sum((x - mx) ** 2 for x in xs)
        beta = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / vx if vx > 0 else 0.0
        res = [y - my - beta * (x - mx) for x, y in zip(xs, ys)]
        window = res[:len(res) - p["skip"]]
        sd = _std(window) if len(window) > 1 else 0
        return sum(window) / sd if sd > 0 else None


MOMENTUM_V2 = [Mom2Plain, Mom2High52, Mom2LowVol, Mom2Residual]
GRID = {"top": [10, 15, 20], "weighting": ["equal", "inverse_vol"], "regime_filter": [False, True]}
