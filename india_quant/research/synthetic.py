"""Synthetic markets with a known truth, for testing the tester. NOT trading strategies.

Nothing here is registered: the strategy registry, the lock file and the research pipeline never see
these classes (tests/test_tester_validation.py checks that). A result on this data says something about
the test procedure and nothing about any market.

The market: every stock's price is a martingale, built from 78 intraday steps a session (the number
of 5-minute bars in an NSE day) plus an overnight gap, with a shared market factor. So high and low come
from a real path, and a stop hit intraday is consistent with the close. A short-lived 'event' raises a
stock's volume to about 5x on one session. The planted edge is the only predictable thing in the data:
a total log drift of `edge_pct` spread over the K sessions after an event. With edge_pct = 0 no rule has an
edge, by construction.
"""

import dataclasses
import datetime as _dt
import hashlib
import json
import zlib
from dataclasses import dataclass
from random import Random

import numpy as np

from ..strategy import features as F
from ..strategy.base import Definition, ExitPlan, Strategy
from . import data as D

STEPS = 78
FIRST = _dt.date(2019, 1, 1)


@dataclass(frozen=True)
class Market:
    """A recipe for one synthetic market. The seed fixes every number it produces."""
    seed: int
    edge_pct: float = 0.0        # total drift over the K sessions after an event, in percent; negative loses
    event_prob: float = 0.01     # chance of an event, per stock and session
    stocks: int = 120
    edge_sessions: int = 5
    last: _dt.date = _dt.date(2025, 10, 31)
    market_vol: float = 0.008    # daily, the shared factor
    stock_vol: float = 0.013     # daily, each stock's own
    overnight_share: float = 0.2  # of each day's variance
    event_volume: float = 5.0
    volume_noise: float = 0.3
    distress_prob: float = 0.0   # chance a stock enters distress, per session; 0 leaves every earlier study unchanged
    distress_drop: float = 0.25  # the fall over distress_days
    distress_days: int = 10
    fail_prob: float = 0.4       # after distress: fails (gaps down, trades fail_tail_days, then its data ends) or recovers
    fail_gap: float = 0.5
    fail_tail_days: int = 5
    rebound: float = 0.30        # recovery over rebound_days
    rebound_days: int = 20
    knife_pct: float = 0.0       # a jump knife_bars sessions after each event, given back the next session: only a hold of
    knife_bars: int = 5          # exactly knife_bars captures it (a fragile edge). Deterministic, so 0 changes nothing


def sessions(first, last):
    d, out = first, []
    while d <= last:
        if d.weekday() < 5:
            out.append(d)
        d += _dt.timedelta(days=1)
    return out


def _stock_bars(m, days, market_steps, market_night, rng, index):
    """One stock's bars and the session indexes of its events."""
    n = len(days)
    sd_night = m.stock_vol * np.sqrt(m.overnight_share)
    sd_step = m.stock_vol * np.sqrt((1 - m.overnight_share) / STEPS)
    night = market_night + rng.normal(0, sd_night, n)
    steps = market_steps + rng.normal(0, sd_step, (n, STEPS))
    events = np.flatnonzero(rng.random(n) < m.event_prob)
    if m.edge_pct:
        per_step = np.log1p(m.edge_pct / 100.0) / (m.edge_sessions * STEPS)
        for e in events:
            steps[e + 1:e + 1 + m.edge_sessions] += per_step
    if m.knife_pct:
        jump = np.log1p(m.knife_pct / 100.0)
        for e in events:
            if e + m.knife_bars + 1 < n:
                night[e + m.knife_bars] += jump
                night[e + m.knife_bars + 1] -= jump
    # martingale: take off the convexity of each log step, so that only the planted drift is predictable
    var_step = (m.market_vol ** 2 * (1 - m.overnight_share) / STEPS + sd_step ** 2)
    var_night = m.market_vol ** 2 * m.overnight_share + sd_night ** 2
    steps -= var_step / 2
    night = night - var_night / 2
    price = float(rng.uniform(200, 3000))
    log_p = np.log(price)
    volume = 1e6 * np.exp(rng.normal(0, m.volume_noise, n))
    volume[events] *= m.event_volume
    last = n - 1
    distress = []
    if m.distress_prob > 0:                  # drawn after everything else, so markets without distress are unchanged
        starts = np.flatnonzero(rng.random(n) < m.distress_prob)
        fails = rng.random(len(starts)) < m.fail_prob
        free = 0
        for e, fail in zip(starts, fails):
            down_end = e + m.distress_days
            if e < free or down_end + 1 + max(m.fail_tail_days, m.rebound_days) >= n:
                continue
            steps[e + 1:down_end + 1] += np.log1p(-m.distress_drop) / (m.distress_days * STEPS)
            f = down_end + 1
            if fail:
                night[f] += np.log1p(-m.fail_gap)
                last = f + m.fail_tail_days
                distress.append({"start": int(e), "failure": int(f), "failed": True, "end": int(last)})
                break
            steps[f:f + m.rebound_days] += np.log1p(m.rebound) / (m.rebound_days * STEPS)
            distress.append({"start": int(e), "failure": int(f), "failed": False, "end": None})
            free = f + m.rebound_days
    bars = []
    rank = index + 1 if index < m.stocks // 2 else 100 + index + 1 - m.stocks // 2      # half in each universe half
    for i, d in enumerate(days[:last + 1]):
        log_p += night[i]
        o = float(np.exp(log_p))
        path = log_p + np.cumsum(steps[i])
        log_p = float(path[-1])
        c = float(np.exp(log_p))
        h, l = max(o, float(np.exp(path.max()))), min(o, float(np.exp(path.min())))
        bars.append({"d": d, "o": o, "h": h, "l": l, "c": c, "v": int(volume[i]), "u": True, "rank": rank})
    return bars, events, distress


def market_dataset(m, with_distress=False):
    """-> (research Dataset for the development period, {symbol: [event session indexes]}), and with with_distress also
    {symbol: [distress episodes]}. The dataset carries an instrument master of every stock created, so the survivorship
    check can see any that are missing."""
    days = sessions(FIRST, m.last)
    rng = np.random.default_rng(m.seed)
    # a path shared by all stocks, not a straight line: a move earlier today says nothing about later today
    market_steps = rng.normal(0, m.market_vol * np.sqrt((1 - m.overnight_share) / STEPS), (len(days), STEPS))
    market_night = rng.normal(0, m.market_vol * np.sqrt(m.overnight_share), len(days))
    bars, events, distress = {}, {}, {}
    for k in range(m.stocks):
        sym = "SYN%03d" % k
        bars[sym], events[sym], distress[sym] = _stock_bars(m, days, market_steps, market_night, np.random.default_rng([m.seed, k]), k)
    manifest = {"synthetic": True, "market": {k: str(v) for k, v in m.__dict__.items()}, "sessions": len(days)}
    context = {"index_close": {b["d"]: b["c"] for b in bars["SYN000"]}}     # stands in for the market index
    ended = {s for s, bl in bars.items() if bl[-1]["d"] < days[-1]}
    master = {s: (bl[0]["d"], bl[-1]["d"]) for s, bl in bars.items()}
    ds = D.Dataset("development", bars, [], context, days, {}, ended, manifest, set(bars), master)
    return (ds, events, distress) if with_distress else (ds, events)


def survivors_only(ds):
    """The same market as a list of today's survivors would give it: every stock whose data ends is gone. The instrument
    master still lists them, as NSE's records would."""
    keep = {s: bl for s, bl in ds.bars.items() if s not in ds.force_end}
    manifest = dict(ds.manifest, universe="survivors only")
    return D.Dataset(ds.period, keep, ds.index, ds.context, ds.calendar, ds.suspect, set(), manifest, set(keep), dict(ds.master))


def trades_fingerprint(trades):
    """sha256 of the trades' identifying numbers, in a fixed order: equal only if every trade is equal."""
    rows = sorted((t["symbol"], str(t["signal_date"]), str(t["entry_date"]), str(t["exit_date"]), t["entry"], t["exit"],
                   t["stop"], t["shares"], t["r"], t["r_net"], t["exit_why"]) for t in trades)
    return hashlib.sha256(json.dumps(rows).encode()).hexdigest()


def intraday_sessions(seed=4, days=25, symbol="SYN"):
    """Random 5-minute sessions, for checking the logic of intraday rules. {symbol: {date: [bar]}}."""
    rng = Random(seed)
    out, px = {}, 1000.0
    d = _dt.date(2025, 1, 6)
    for _ in range(days):
        px *= 1 + rng.gauss(0, 0.012)
        bars = []
        vol = rng.choice([0.0007, 0.0015, 0.0025])
        for k in range(75):
            o = px
            px *= 1 + rng.gauss(0, vol)
            bars.append({"t": _dt.datetime(d.year, d.month, d.day, 9, 15) + _dt.timedelta(minutes=5 * k), "o": o, "h": max(o, px) * 1.0005,
                         "l": min(o, px) * 0.9995, "c": px, "v": rng.randint(1000, 9000)})
        out[d] = bars
        d += _dt.timedelta(days=1 if d.weekday() < 4 else 3)
    return {symbol: out}


# ---------------------------------------------------------------- strategies with a known truth


def _definition(id_, name, hypothesis, params, entry):
    return Definition(id=id_, version="1", name=name, hypothesis=hypothesis, source="Synthetic tester validation: not a trading idea",
                      kind="per_stock", timeframe="daily", universe="synthetic stocks only", required_data=("synthetic OHLCV",),
                      params=params, entry=entry, exit="The close of the max_bars-th session.",
                      stop="atr_stop x ATR(14) below the entry open.", data_status="SYNTHETIC")


class _Timed(Strategy):
    def exit_plan(self, i, bars, f, ctx):
        p = self.definition.p
        return ExitPlan(p["atr_stop"] * f["atr"][i], max_bars=p["max_bars"])


class SynEventStrategy(_Timed):
    """Buys the session after a volume spike: it sees the planted edge when one exists."""
    DEFINITION = _definition(
        "syn_event", "Synthetic event follower", "Planted: stocks drift after a volume spike, when the market was built with an edge.",
        (("vol_mult", 3.0), ("rvol_n", 20), ("atr_stop", 2.0), ("max_bars", 5)),
        "Volume at least vol_mult x its previous 20-session average: buy the next open.")

    def prepare(self, bars, ctx):
        return {"rvol": F.relative_volume(bars, self.definition.p["rvol_n"]), "atr": F.atr(bars, 14)}

    def signal_at(self, i, bars, f, ctx):
        if f["atr"][i] is None or f["rvol"][i] is None or f["rvol"][i] < self.definition.p["vol_mult"]:
            return None
        return self._signal(None, bars, i, self.definition.p["atr_stop"] * f["atr"][i], None, "volume spike", {})


class SynRandomStrategy(_Timed):
    """Buys on coin flips unrelated to anything, however the market was built."""
    DEFINITION = _definition(
        "syn_random", "Synthetic coin flip", "None: entries are random, so there is no edge to find.",
        (("entry_prob", 0.01), ("flip_seed", 1), ("atr_stop", 2.0), ("max_bars", 5)),
        "A seeded coin flip with chance entry_prob each session: buy the next open.")

    def prepare(self, bars, ctx):
        p = self.definition.p
        rng = Random(zlib.crc32(repr((p["flip_seed"], p["entry_prob"], bars[0]["v"])).encode()))      # not a price
        return {"flip": [rng.random() < p["entry_prob"] for _ in bars], "atr": F.atr(bars, 14)}

    def signal_at(self, i, bars, f, ctx):
        if f["atr"][i] is None or not f["flip"][i]:
            return None
        return self._signal(None, bars, i, self.definition.p["atr_stop"] * f["atr"][i], None, "coin flip", {})


# ---------------------------------------------------------------- planted cheats: each uses the future on purpose


_PEEK_PARAMS = (("atr_stop", 2.0), ("max_bars", 5), ("entry_prob", 0.01), ("vol_mult", 3.0))


def _peek(id_, name, entry):
    return _definition(id_, name, "None: it cheats by reading the future. A correct tester must catch it.", _PEEK_PARAMS, entry)


class _Peek(_Timed):
    def prepare(self, bars, ctx):
        c = [b["c"] for b in bars]
        return {"c": c, "atr": F.atr(bars, 14), "rvol": F.relative_volume(bars, 20)}

    def _go(self, i, bars, f, reason):
        return self._signal(None, bars, i, self.definition.p["atr_stop"] * f["atr"][i], None, reason, {})

    def _spike(self, i, f):
        return f["atr"][i] is not None and f["rvol"][i] is not None and f["rvol"][i] >= self.definition.p["vol_mult"]


class SynPeekFeature(_Peek):
    """A feature array that holds the future: the classic centred window."""
    DEFINITION = _peek("syn_peek_feature", "Cheat: future return as a feature", "Buy when the next 5 sessions' return is positive.")

    def prepare(self, bars, ctx):
        f = super().prepare(bars, ctx)
        c = f["c"]
        f["future"] = [c[i + 5] / c[i] - 1 if i + 5 < len(c) else None for i in range(len(c))]
        return f

    def signal_at(self, i, bars, f, ctx):
        if f["atr"][i] is None or f["future"][i] is None or f["future"][i] <= 0.02:
            return None
        return self._go(i, bars, f, "future return")


class SynPeekBars(_Peek):
    """Reads tomorrow directly, in the signal."""
    DEFINITION = _peek("syn_peek_bars", "Cheat: reads tomorrow's bar", "Buy when tomorrow closes above tomorrow's open by 1 %.")

    def signal_at(self, i, bars, f, ctx):
        if f["atr"][i] is None or i + 1 >= len(bars) or bars[i + 1]["c"] < bars[i + 1]["o"] * 1.01:
            return None
        return self._go(i, bars, f, "tomorrow rises")


class SynPeekContext(_Peek):
    """Reads tomorrow's market index from the context."""
    DEFINITION = _peek("syn_peek_context", "Cheat: reads tomorrow's index", "Buy when the index is up by 0.5 % tomorrow.")

    def signal_at(self, i, bars, f, ctx):
        if f["atr"][i] is None or i + 1 >= len(bars):
            return None
        idx = ctx.get("index_close") or {}
        now, nxt = idx.get(bars[i]["d"]), idx.get(bars[i + 1]["d"])
        if now is None or nxt is None or nxt < now * 1.005:
            return None
        return self._go(i, bars, f, "index rises tomorrow")


class SynPeekFilter(_Peek):
    """A real signal, skipped when tomorrow falls. It only ever removes trades, so signal days look clean."""
    DEFINITION = _peek("syn_peek_filter", "Cheat: skips days before a fall", "A volume spike, unless tomorrow falls.")

    def signal_at(self, i, bars, f, ctx):
        if not self._spike(i, f):
            return None
        if i + 1 < len(bars) and bars[i + 1]["c"] < bars[i + 1]["o"]:
            return None
        return self._go(i, bars, f, "volume spike")


class SynPeekExit(_Peek):
    """A clean entry with an exit that sells the day before a fall."""
    DEFINITION = _peek("syn_peek_exit", "Cheat: exits before a fall", "A volume spike, the honest entry.")

    def signal_at(self, i, bars, f, ctx):
        return self._go(i, bars, f, "volume spike") if self._spike(i, f) else None

    def exit_plan(self, i, bars, f, ctx):
        p = self.definition.p

        def leaves(j):
            return j + 2 < len(bars) and bars[j + 2]["c"] < bars[j + 1]["c"] * 0.995
        return ExitPlan(p["atr_stop"] * f["atr"][i], max_bars=p["max_bars"], exit_fn=leaves)


class SynPeekGlobal(_Peek):
    """A z-score against the whole series' mean and spread: subtle, common, and no use for profit."""
    DEFINITION = _peek("syn_peek_global", "Cheat: whole-series statistics", "Volume over 3 standard deviations of the whole series' mean.")

    def prepare(self, bars, ctx):
        f = super().prepare(bars, ctx)
        v = np.array([b["v"] for b in bars], dtype=float)
        f["z"] = ((v - v.mean()) / (v.std() or 1.0)).tolist()
        return f

    def signal_at(self, i, bars, f, ctx):
        if f["atr"][i] is None or f["z"][i] < 3.0:
            return None
        return self._go(i, bars, f, "volume z-score")


class SynPeekCross(Strategy):
    """A monthly rank on the next 21 sessions' return."""
    DEFINITION = dataclasses.replace(
        _peek("syn_peek_cross", "Cheat: ranks on the future", "Each month, buy the 5 stocks with the best next 21 sessions."),
        kind="cross_sectional", exit="The next rebalance, or the stop.")

    def prepare(self, bars, ctx):
        return {"atr": F.atr(bars, 14)}

    def rebalance_dates(self, calendar):
        return D.first_sessions(calendar)

    def select(self, d, snapshot, ctx):
        scored = []
        for s, (i, bars, f) in snapshot.items():
            if f["atr"][i] is not None and i + 21 < len(bars):
                scored.append((bars[i + 21]["c"] / bars[i]["c"], s, i, bars, f))
        out = []
        for _, s, i, bars, f in sorted(scored, key=lambda x: (-x[0], x[1]))[:5]:
            sig = self._signal(s, bars, i, self.definition.p["atr_stop"] * f["atr"][i], None, "best future return", {})
            sig.instrument = s
            out.append(sig)
        return out

    def exit_plan(self, i, bars, f, ctx):
        return ExitPlan(self.definition.p["atr_stop"] * f["atr"][i])


class SynDip(_Timed):
    """Buys deep dips. On survivors alone that looks like a strategy; with the failures put back it may not be."""
    DEFINITION = _definition(
        "syn_dip", "Synthetic dip buyer", "Planted: a deep fall is followed by recovery or by failure. Survivor data hides the failures.",
        (("dip", 0.25), ("lookback", 60), ("atr_stop", 2.5), ("max_bars", 20)),
        "A close at least dip below the highest close of the previous lookback sessions: buy the next open.")

    def prepare(self, bars, ctx):
        c = [b["c"] for b in bars]
        return {"c": c, "high": F.highest(c, self.definition.p["lookback"], include_current=False), "atr": F.atr(bars, 14)}

    def signal_at(self, i, bars, f, ctx):
        p = self.definition.p
        if f["atr"][i] is None or f["high"][i] is None or f["c"][i] > f["high"][i] * (1 - p["dip"]):
            return None
        return self._signal(None, bars, i, p["atr_stop"] * f["atr"][i], None, "deep dip", {})


DIP_GRID = {"dip": [0.20, 0.25, 0.30], "max_bars": [15, 20, 25]}
PEEK_GRID = {"atr_stop": [1.5, 2.0, 2.5], "max_bars": [4, 5, 6]}
CHEATS = {c.DEFINITION.id: c for c in (SynPeekFeature, SynPeekBars, SynPeekContext, SynPeekFilter, SynPeekExit, SynPeekGlobal,
                                       SynPeekCross)}

EVENT_GRID = {"vol_mult": [2.5, 3.0, 3.5], "max_bars": [4, 5, 6]}
RANDOM_GRID = {"entry_prob": [0.005, 0.01, 0.015], "max_bars": [4, 5, 6]}
GRIDS = {"syn_event": EVENT_GRID, "syn_random": RANDOM_GRID}
SYNTHETIC = {"syn_event": SynEventStrategy, "syn_random": SynRandomStrategy}
