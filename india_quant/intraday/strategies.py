"""Intraday strategies, and which strategies the intraday runtime may run at all.

Timeframe compatibility is explicit. Every strategy the intraday runtime loads declares what it evaluates:
  "1m" / "5m" / "15m"   completed candles of that timeframe only (the candle engine must build it)
  "tick"                every validated QUOTE print (the engine's TEST threshold strategy)
A daily research strategy (registry, timeframe "1d") is never loaded here: it decides on completed daily bars in the
daily engine, with its research and holdout boundaries, and nowhere else. Every exclusion is listed with its reason.

A candle strategy sees a CANDLE event only after the candle closed (the candle engine never emits an open candle), and
only its own history of completed candles: it cannot see a later price. It refuses to signal on a candle whose quality
it does not accept (by default: feed_outage, stale_ticks), or when the instrument has no fresh quote to execute on; every
refusal is a note on the ledger. Its signals carry the price it saw and the data-quality status.

Loading a strategy is not permission to trade: the engine's activation gate still decides every order. A TEST strategy
trades only TEST* instruments; a research intraday strategy with no approved registry status has every order rejected.
"""

import datetime as _dt
import logging

from ..engine.models import Signal


def capped_qty(ctx, price, stop):
    """The engine's risk-based size (sizing_risk_pct of capital lost at the stop), capped so the order fits the engine's
    own per-order value and per-position limits. A tight stop otherwise asks for more than the limits allow and every
    such order is refused (seen live 16 Nov: ITC sized at Rs 53,187 against a Rs 50,000 limit). Only ever smaller than
    the uncapped size; None (engine sizing) when the engine is not reachable."""
    e = getattr(ctx, "e", None)
    if e is None or stop is None or not price:
        return None
    from .. import limits as L                                 # the one sizing rule, in the trading sleeve (fix plan B2)
    cap = e.broker.state.capital or 0.0
    sl, _, share = L.engine_limits(e.cfg, getattr(ctx, "strategy_id", None))
    return L.position_size(cap * share, price, stop, sl, e.cfg["risk"]["max_order_qty"]) or None

log = logging.getLogger("india_quant.intraday")

BLOCKING_QUALITY = ("feed_outage", "stale_ticks")


def candle_start(ev):
    """A CANDLE event's id is C|<tf>|<instrument>|<start iso>."""
    return _dt.datetime.fromisoformat(ev.event_id.split("|", 3)[3])


class IntradayCandleStrategy:
    test = False
    kind = "intraday"
    version = "runtime"                      # a registered strategy reports its registry version (RegistryIntraday)
    eval_sink = None                         # set by the runtime: callable(record); one record per evaluated candle

    def __init__(self, cfg):
        self.id = cfg["id"]
        self.cfg = cfg
        self.timeframe = cfg["timeframe"]
        self.instruments = set(cfg.get("instruments") or []) or None
        self.p = dict(cfg.get("params") or {})
        self.history = {}                     # instrument -> [completed candle dicts], in order
        self.last_quote = {}                  # instrument -> ts of its last fresh QUOTE (the runtime keeps it current)
        self.block = tuple(self.p.get("blocking_quality", BLOCKING_QUALITY))
        # the instrument classes it trades (broker.universe); an equity-stock strategy by default. The runtime supplies
        # classes_of(symbol) from the day's classified universe; with none, every instrument is UNKNOWN: never traded
        self.classes = tuple(cfg.get("instrument_classes") or ("EQUITY",))
        self.classes_of = lambda symbol: "UNKNOWN"

    def eligible(self, instrument):
        return self.classes_of(instrument) in self.classes

    def _mine(self, ev):
        return (ev.kind == "CANDLE" and ev.timeframe == self.timeframe and self.eligible(ev.instrument_id)
                and (self.instruments is None or ev.instrument_id in self.instruments))

    def observe(self, ev):
        """The candle joins this strategy's history, once. -> (candle, history before it), or None (not mine, or seen).
        The runtime also calls it for a candle the engine already processed before a restart: the history is rebuilt
        exactly, and nothing is decided again."""
        if not self._mine(ev):
            return None
        c = {"start": candle_start(ev), "o": ev.open, "h": ev.high, "l": ev.low, "c": ev.price, "v": ev.volume,
             "quality": [q for q in (ev.quality or "").split(",") if q]}
        hist = self.history.setdefault(ev.instrument_id, [])
        if hist and hist[-1]["start"] >= c["start"]:
            return None                                            # seen (a replay): never evaluated twice
        prior = list(hist)
        hist.append(c)
        return c, prior

    def _audit(self, ev, c, result, reason):
        """The evaluation record: which strategy and version looked at which instrument's candle, and what came of it.
        Written after the decision is made; it can change nothing."""
        if self.eval_sink is not None:
            try:
                self.eval_sink({"strategy": self.id, "version": str(self.version), "instrument": ev.instrument_id,
                                "timeframe": self.timeframe, "candle": c["start"].isoformat(), "at": ev.ts.isoformat(),
                                "result": result, "reason": reason})
            except Exception:                                      # an audit failure never touches trading
                log.exception("evaluation record not written")

    def evaluate(self, ev, ctx):
        seen = self.observe(ev)
        if seen is None:
            return [], []
        c, prior = seen
        bad = [q for q in c["quality"] if q in self.block]
        if bad:
            self._audit(ev, c, "skipped", "data quality: %s" % ",".join(bad))
            return [], ["%s %s candle %s: not evaluated, data quality %s" % (ev.instrument_id, self.timeframe,
                                                                             c["start"].strftime("%H:%M"), ",".join(bad))]
        q = self.last_quote.get(ev.instrument_id)
        limit = self.p.get("max_quote_age_seconds", 10.0)
        if q is None or (ev.ts - q).total_seconds() > limit:
            self._audit(ev, c, "skipped", "no fresh quote")
            return [], ["%s: no fresh quote (last %s): no new risk" % (ev.instrument_id, q.isoformat() if q else "never")]
        signals, notes = self.decide(ev, c, prior, ctx)
        self._audit(ev, c, "signal" if signals else "no_signal",
                    (signals[0].reason if signals else ("; ".join(notes)[:200] or "entry rule not met")))
        return signals, notes

    def decide(self, ev, c, prior, ctx):
        raise NotImplementedError

    def quality(self, c):
        return ",".join(c["quality"]) or "ok"


class IntradayTestBreakout(IntradayCandleStrategy):
    """TEST ONLY: flat, no working entry, and the candle closed above the highs of the previous `lookback` candles: buy
    `qty`, stop at the candle's low. Its exits (target, trail, holding time) come from its configuration."""

    test = True

    def decide(self, ev, c, prior, ctx):
        n = int(self.p.get("lookback", 3))
        if ctx.held(self.id, ev.instrument_id) > 0:
            return [], []
        working = ctx.working(self.id, ev.instrument_id)
        if working:
            return [], ["%s: entry %s still %s" % (ev.instrument_id, working[0].order_id, working[0].state)]
        if len(prior) < n:
            return [], ["%s: %d of %d candles for the breakout level" % (ev.instrument_id, len(prior), n)]
        level = max(x["h"] for x in prior[-n:])
        if c["c"] <= level:
            return [], []
        stop = round(c["l"], 2)
        if stop >= c["c"]:
            return [], ["%s: candle low %.2f leaves no room below the close %.2f" % (ev.instrument_id, c["l"], c["c"])]
        otype = self.p.get("order_type", "MARKET")
        return [Signal(self.id, ev.instrument_id, "BUY", ev.event_id, ev.ts,
                       "%s candle %s closed %.2f above the %d-candle high %.2f; stop at its low %.2f" % (
                           self.timeframe, c["start"].strftime("%H:%M"), c["c"], n, level, stop),
                       stop_loss=stop, qty=self.p.get("qty"), order_type=otype,
                       limit_price=round(c["c"], 2) if otype == "LIMIT" else None, product=self.p.get("product", "MIS"),
                       test=True, sector=self.cfg.get("sector"), exit_spec=self.cfg.get("exits"), price=c["c"],
                       data_quality=self.quality(c))], []


class IntradayOpeningRange(IntradayCandleStrategy):
    """Research-style: the high of the first `range_minutes` is the opening range; the first candle after it that
    closes above it is a BUY, stop at the range low. Not approved: every order it asks for is rejected by the gate."""
    OWN_EXITS = True          # every entry carries its stop, target and time exit (exit_spec)

    def decide(self, ev, c, prior, ctx):
        rm = int(self.p.get("range_minutes", 15))
        day = [x for x in prior if x["start"].date() == c["start"].date()]
        if not day:
            return [], []
        first = day[0]["start"]
        if first.hour * 60 + first.minute != 9 * 60 + 15:
            return [], []          # no candle at 09:15 (a late start): there is no opening range today (seen live 16 Nov)
        rng = [x for x in day if x["start"] < first + _dt.timedelta(minutes=rm)]
        if c["start"] < first + _dt.timedelta(minutes=rm) or len(rng) * {"1m": 1, "5m": 5, "15m": 15}[self.timeframe] < rm:
            return [], []
        if any(x["start"] >= first + _dt.timedelta(minutes=rm) and x["c"] > max(r["h"] for r in rng) for x in day):
            return [], []                                          # already broke out today
        hi, lo = max(r["h"] for r in rng), min(r["l"] for r in rng)
        if c["c"] <= hi or ctx.held(self.id, ev.instrument_id) > 0:
            return [], []
        return [Signal(self.id, ev.instrument_id, "BUY", ev.event_id, ev.ts,
                       "closed %.2f above the %d-minute opening range high %.2f" % (c["c"], rm, hi), stop_loss=round(lo, 2),
                       qty=capped_qty(ctx, c["c"], round(lo, 2)), product="MIS", sector=self.cfg.get("sector"), price=c["c"],
                       data_quality=self.quality(c), exit_spec=_time_exit_spec(c["start"], self.timeframe,
                                                                               square_off()))], []


# ---------------------------------------------------------------- research candidates (UNAPPROVED)
#
# Each candidate's decision is a pure function rule(candle, prior, params) of the completed candle and the instrument's
# completed history before it: nothing later can reach it. The same function drives the live paper runtime (decide())
# and the research harness (india_quant.intraday.research), so what is tested is what would trade. None is registered
# or approved: the activation gate rejects every order they ask for until independent evidence supports them
# (docs/INTRADAY.md, "Strategy approval criteria").

TF_MIN = {"1m": 1, "5m": 5, "15m": 15}


def _hm(t):
    return t.hour * 60 + t.minute


def _today(c, prior):
    return [x for x in prior if x["start"].date() == c["start"].date()]


_SQUARE_OFF = {}


def square_off():
    """THE intraday square-off time (config/intraday/intraday.json "square_off"; fix plan B3): every intraday strategy's
    time exit, live and in research, before NSE's 15:15 close of continuous trading."""
    if "t" not in _SQUARE_OFF:
        from .runtime import load_intraday_config
        _SQUARE_OFF["t"] = load_intraday_config()["square_off"]
    return _SQUARE_OFF["t"]


def _exit_spec(entry, stop, target, start, tf, square_off=None):
    """Target as a % above the entry reference; the time exit at square_off (before the 15:15 MIS square-off)."""
    hh, mm = map(int, (square_off or globals()["square_off"]()).split(":"))
    end = start.replace(hour=hh, minute=mm, second=0, microsecond=0)
    hold = max(60, int((end - (start + _dt.timedelta(minutes=TF_MIN[tf]))).total_seconds()))
    return {"stop_pct": None, "target_pct": round((target / entry - 1) * 100, 4), "trail_pct": None, "partials": [],
            "max_hold_seconds": hold, "max_hold_sessions": None}


def _time_exit_spec(start, tf, square_off=None):
    """No target: the stop (the signal's stop_loss) or the time exit at square_off, before NSE's 15:15 closing auction.
    Without it the engine applied its swing default (a 5% stop, 20 sessions) and only the broker's square-off closed the
    position (seen 17 Nov 2026)."""
    hh, mm = map(int, (square_off or globals()["square_off"]()).split(":"))
    end = start.replace(hour=hh, minute=mm, second=0, microsecond=0)
    hold = max(60, int((end - (start + _dt.timedelta(minutes=TF_MIN[tf]))).total_seconds()))
    return {"stop_pct": None, "target_pct": None, "trail_pct": None, "partials": [], "max_hold_seconds": hold,
            "max_hold_sessions": None}


def orb_volume_rule(c, prior, p):
    """Opening-range breakout with volume confirmation.

    Hypothesis: when the first `range_minutes` set a range of normal width and a later candle closes above it on volume
    well above the range's own, buyers have taken control for the session; the range low is where that is wrong.
    Entry: the FIRST completed candle after the range whose close is above the range high, with volume at least
    vol_mult x the range candles' mean volume, before last_entry. Stop: the range low (or its midpoint). Target:
    target_r x the risk. Time exit: square_off. One entry per instrument per day.
    No trade: a range narrower than min_range_pct or wider than max_range_pct of the price; any range candle with a
    data-quality flag; missing volume; an earlier close above the range today (the first breakout only)."""
    tfm = TF_MIN[p.get("timeframe", "5m")]
    rm = int(p.get("range_minutes", 15))
    day = _today(c, prior)
    if not day:
        return None
    first = day[0]["start"]
    if _hm(first) != 9 * 60 + 15:
        return None                                   # the range must start at the open (a late first candle: no range)
    end = first + _dt.timedelta(minutes=rm)
    rng = [x for x in day if x["start"] < end]
    if c["start"] < end or len(rng) * tfm < rm:
        return None
    missing = sum(1 for x in rng if x["v"] is None)
    if any(x["quality"] for x in rng) or missing > p.get("allow_missing_volume", 0) or c["v"] is None:
        return None
    hi, lo = max(x["h"] for x in rng), min(x["l"] for x in rng)
    width = (hi - lo) / hi * 100
    if not (p.get("min_range_pct", 0.3) <= width <= p.get("max_range_pct", 2.5)):
        return None
    if any(x["start"] >= end and x["c"] > hi for x in day):
        return None                                   # not the first close above the range today
    hh, mm = map(int, p.get("last_entry", "13:30").split(":"))
    if _hm(c["start"]) + tfm > hh * 60 + mm or c["c"] <= hi:
        return None
    known = [x["v"] for x in rng if x["v"] is not None]
    mean_v = sum(known) / len(known)
    if mean_v <= 0 or c["v"] < p.get("vol_mult", 1.5) * mean_v:
        return None
    stop = (hi + lo) / 2 if p.get("stop", "range_low") == "range_mid" else lo
    risk = c["c"] - stop
    if risk <= 0:
        return None
    return {"entry_ref": c["c"], "stop": round(stop, 2), "target": round(c["c"] + p.get("target_r", 2.0) * risk, 2),
            "reason": "closed %.2f above the %d-minute range %.2f-%.2f (%.2f%% wide) on %.1fx its volume" % (
                c["c"], rm, lo, hi, width, c["v"] / mean_v)}


def vwap_reclaim_rule(c, prior, p):
    """Session-VWAP reclaim after a stretch below it.

    Hypothesis: a liquid stock that trades well below its session VWAP and then closes back above it, on a rising
    candle, has seen the selling absorbed; it tends to drift on toward where most of the day's volume traded and above.
    Entry: a completed candle after not_before that closes above the session VWAP (from completed candles only:
    typical price x volume), closes above its open, where one of the previous `lookback` candles closed at least
    dev_pct below the VWAP of its time. Stop: the lowest low of those candles. Target: target_r x the risk. Time exit:
    square_off. One entry per instrument per day.
    No trade: before not_before or after last_entry; missing volume anywhere today; a risk under min_risk_pct of the
    price (noise) or over max_risk_pct (too wide for intraday); any flagged candle among those used."""
    tfm = TF_MIN[p.get("timeframe", "5m")]
    day = _today(c, prior)
    seq = day + [c]
    if not day or _hm(day[0]["start"]) != 9 * 60 + 15:
        return None
    if sum(1 for x in seq if x["v"] is None) > p.get("allow_missing_volume", 0) or c["v"] is None:
        return None
    hh, mm = map(int, p.get("not_before", "09:45").split(":"))
    lh, lm = map(int, p.get("last_entry", "14:00").split(":"))
    if _hm(c["start"]) < hh * 60 + mm or _hm(c["start"]) + tfm > lh * 60 + lm:
        return None
    pv = vol = 0.0
    vwaps = []
    for x in seq:
        if x["v"] is not None:                        # an allowed missing volume (research data) adds no weight
            pv += (x["h"] + x["l"] + x["c"]) / 3 * x["v"]
            vol += x["v"]
        vwaps.append(pv / vol if vol > 0 else None)
    if vwaps[-1] is None or c["c"] <= vwaps[-1] or c["c"] <= c["o"]:
        return None
    n = int(p.get("lookback", 6))
    window = list(zip(seq[-n - 1:-1], vwaps[-n - 1:-1]))
    if not window or any(x["quality"] for x, _ in window) or c["quality"]:
        return None
    if vwaps[-2] is not None and seq[-2]["c"] > vwaps[-2]:
        return None                                   # the previous candle was already above: not a reclaim
    if not any(w is not None and x["c"] <= w * (1 - p.get("dev_pct", 0.4) / 100) for x, w in window):
        return None
    stop = min(x["l"] for x, _ in window)
    risk = c["c"] - stop
    if risk <= 0 or not (p.get("min_risk_pct", 0.2) <= risk / c["c"] * 100 <= p.get("max_risk_pct", 2.0)):
        return None
    return {"entry_ref": c["c"], "stop": round(stop, 2), "target": round(c["c"] + p.get("target_r", 1.5) * risk, 2),
            "reason": "closed %.2f back above the session VWAP %.2f after a close %.2f%%+ below it; stop at the low %.2f" % (
                c["c"], vwaps[-1], p.get("dev_pct", 0.4), stop)}


class RuleCandidate(IntradayCandleStrategy):
    """A research candidate: its rule decides; this wrapper adds the position checks and the signal. Unapproved."""
    OWN_EXITS = True          # every entry carries its stop, target and time exit (exit_spec)

    rule = None

    def decide(self, ev, c, prior, ctx):
        if ctx.held(self.id, ev.instrument_id) > 0 or ctx.working(self.id, ev.instrument_id):
            return [], []
        if self.entered.get(ev.instrument_id) == c["start"].date():
            return [], []
        p = dict(self.p, timeframe=self.timeframe)
        d = type(self).rule(c, prior, p)
        if d is None:
            return [], []
        self.entered[ev.instrument_id] = c["start"].date()
        return [Signal(self.id, ev.instrument_id, "BUY", ev.event_id, ev.ts, d["reason"], stop_loss=d["stop"],
                       qty=capped_qty(ctx, c["c"], d["stop"]), product="MIS", sector=self.cfg.get("sector"), price=c["c"], data_quality=self.quality(c),
                       exit_spec=_exit_spec(d["entry_ref"], d["stop"], d["target"], c["start"], self.timeframe,
                                            square_off()))], []

    def __init__(self, cfg):
        super().__init__(cfg)
        self.entered = {}                    # instrument -> the day it last signalled (one entry per day)


class IntradayORBVolume(RuleCandidate):
    rule = staticmethod(orb_volume_rule)


class IntradayVWAPReclaim(RuleCandidate):
    rule = staticmethod(vwap_reclaim_rule)



def registry_decision(rule_obj, c, prior, prev_close=None):
    """A registered intraday strategy's library rule on the day so far. -> (decision dict or None, note or None).
    The day is laid out in 5-minute slots from 09:15 (None where no candle closed); a decision is returned only when the
    rule's FIRST signal of the day is the candle that just closed. No 09:15 candle: no decision (no opening range and no
    session VWAP from the open). Shared by the live shadow book (RegistryIntraday) and the research harness."""
    today = _today(c, prior) + [c]
    if _hm(today[0]["start"]) != 9 * 60 + 15:
        return None, None
    k_now = (_hm(c["start"]) - (9 * 60 + 15)) // 5
    day = [None] * (k_now + 1)
    for x in today:
        k = (_hm(x["start"]) - (9 * 60 + 15)) // 5
        if 0 <= k <= k_now:
            day[k] = {"t": x["start"], "o": x["o"], "h": x["h"], "l": x["l"], "c": x["c"], "v": x["v"] or 0}
    res = rule_obj.session_signal(day, {"prev_close": prev_close})
    if res is None:
        return None, None
    k, stop, target_r, why = res[0], res[1], res[2], res[3]
    if k != k_now:
        return None, "first signalled at an earlier candle (slot %d), not now" % k
    stop = int(stop / 0.05) * 0.05                                   # down onto the NSE tick grid
    price = c["c"]
    if stop >= price or (price - stop) / price < 0.0005:
        return None, "stop %.2f too close to %.2f" % (stop, price)
    return {"entry_ref": price, "stop": round(stop, 2), "target": round(price + target_r * (price - stop), 2),
            "reason": why}, None


def registry_rule(strategy_id):
    """rule(candle, prior, params) for the research harness; params may carry prev_close_by_date {date: close}."""
    from ..strategy import registry
    obj = registry.get(strategy_id)

    def rule(c, prior, p):
        prev = (p.get("prev_close_by_date") or {}).get(c["start"].date())
        return registry_decision(obj, c, prior, prev)[0]
    rule.__name__ = "registry_%s" % strategy_id
    return rule


def opening_range_rule(c, prior, p):
    """intraday_orb as a research rule: the first candle after the first `range_minutes` closing above their high; stop
    at their low; target `target_r` (default 2) times the risk (the runtime's intraday_orb has no fixed target: its
    exits come from the engine's defaults, so this is the closest testable form)."""
    rm = int(p.get("range_minutes", 15))
    day = _today(c, prior)
    if not day or _hm(day[0]["start"]) != 9 * 60 + 15:
        return None
    first = day[0]["start"]
    end = first + _dt.timedelta(minutes=rm)
    rng = [x for x in day if x["start"] < end]
    if c["start"] < end or len(rng) * TF_MIN[p.get("timeframe", "5m")] < rm:
        return None
    hi, lo = max(r["h"] for r in rng), min(r["l"] for r in rng)
    if any(x["start"] >= end and x["c"] > hi for x in day) or c["c"] <= hi:
        return None
    risk = c["c"] - lo
    if risk <= 0:
        return None
    return {"entry_ref": c["c"], "stop": round(lo, 2), "target": round(c["c"] + p.get("target_r", 2.0) * risk, 2),
            "reason": "closed above the %d-minute range high %.2f" % (rm, hi)}


class RegistryIntraday(IntradayCandleStrategy):
    """A REGISTERED intraday research strategy (india_quant.strategy.library: orb_15m, vwap_reclaim,
    intraday_mean_reversion, gap_and_go) run on live completed 5-minute candles. Its own session_signal(day, ctx) decides,
    exactly as written in the library: the day so far is laid out in 5-minute slots from 09:15 (None where no candle
    closed), and it trades only when the rule's FIRST signal of the day is the candle that just closed. Unapproved: only
    the intraday SHADOW book lets its orders through (shadow_book.py); the main book's gate rejects them."""
    OWN_EXITS = True          # every entry carries its stop, target and time exit (exit_spec)

    def __init__(self, cfg):
        super().__init__(cfg)
        from ..strategy import registry
        self.rule = registry.get(cfg["registry_id"], cfg.get("registry_version"))
        self.version = self.rule.definition.version
        self.prev_close = dict(cfg.get("prev_close") or {})
        self.entered = {}

    def decide(self, ev, c, prior, ctx):
        if self.timeframe != "5m" or self.entered.get(ev.instrument_id) == c["start"].date():
            return [], []
        if ctx.held(self.id, ev.instrument_id) > 0 or ctx.working(self.id, ev.instrument_id):
            return [], []
        if self.cfg.get("registry_id") == "gap_and_go" and self.prev_close.get(ev.instrument_id) is None:
            # the gap needs the previous session's close; without it the record says so instead of "entry rule not met"
            return [], ["%s: %s no previous close (the nightly data run has not published the previous session)"
                        % (ev.instrument_id, self.id)]
        d, note = registry_decision(self.rule, c, prior, self.prev_close.get(ev.instrument_id))
        if note and "earlier candle" in note:
            self.entered[ev.instrument_id] = c["start"].date()       # the rule's first signal today: one decision a day
        if d is None:
            return [], (["%s: %s %s" % (ev.instrument_id, self.id, note)] if note else [])
        self.entered[ev.instrument_id] = c["start"].date()
        flat = min(self.rule.definition.p.get("flat_by", "15:15"), square_off())
        return [Signal(self.id, ev.instrument_id, "BUY", ev.event_id, ev.ts, "%s: %s" % (self.id, d["reason"]),
                       stop_loss=d["stop"], qty=capped_qty(ctx, d["entry_ref"], d["stop"]), product="MIS",
                       sector=self.cfg.get("sector"), price=d["entry_ref"], data_quality=self.quality(c),
                       exit_spec=_exit_spec(d["entry_ref"], d["stop"], d["target"], c["start"], self.timeframe, flat))], []


TYPES = {"intraday_test_breakout": IntradayTestBreakout, "intraday_orb": IntradayOpeningRange,
         "intraday_orb_volume": IntradayORBVolume, "intraday_vwap_reclaim": IntradayVWAPReclaim,
         "registry_intraday": RegistryIntraday}
CANDIDATE_RULES = {"intraday_orb_volume": orb_volume_rule, "intraday_vwap_reclaim": vwap_reclaim_rule}


def loader(intraday_cfg, built_timeframes):
    """-> (load(cfg, status_fn) for Engine(strategy_loader=...), excluded: {strategy: reason}). The engine config's own
    strategies (the TEST threshold, tick-level) are kept; registry daily strategies never load here."""
    excluded = {}

    def load(cfg, status_fn=None):
        out = {}
        for s in cfg.get("strategies", []):                       # the daily engine's own list stays the daily engine's
            excluded[s["id"]] = "a daily-engine strategy (config/engine/engine.json); the intraday runtime runs only " \
                                "config/intraday/intraday.json's"
        for s in intraday_cfg.get("strategies", []):
            if not s.get("enabled", True):
                excluded[s["id"]] = "disabled in config/intraday/intraday.json"
                continue
            cls = TYPES.get(s["type"])
            if cls is None:
                excluded[s["id"]] = "unknown intraday type %s" % s["type"]
                continue
            tf = s.get("timeframe")
            if tf not in built_timeframes:
                excluded[s["id"]] = "timeframe %r is not one the candle engine builds (%s)" % (tf, ", ".join(built_timeframes))
                continue
            if cls.test and not cfg["risk"]["allow_test_strategy"]:
                excluded[s["id"]] = "a TEST strategy, and allow_test_strategy is false"
                continue
            out[s["id"]] = cls(s)
        from ..strategy import registry
        for key in registry.keys():
            d = registry.REGISTRY[key]().definition
            if d.id in out:
                continue                                           # loaded (the intraday shadow book only)
            if d.kind == "intraday":
                excluded.setdefault(d.id, "registry intraday research strategy (%s bars): its research has no usable "
                                          "intraday history (docs/VALIDATION_PROTOCOL.md) and it is not approved; the "
                                          "runtime's own candidates are in config/intraday/intraday.json" % d.timeframe)
            else:
                excluded.setdefault(d.id, "daily research strategy (%s): evaluated only on completed daily bars by the "
                                          "daily engine, never on intraday candles" % d.kind)
        return out
    return load, excluded
