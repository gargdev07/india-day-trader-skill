"""The news gate: an entry gate for the engine (Engine(entry_gates=[...])). It can only REFUSE a new entry; it never
places, sizes, exits or loosens anything, and the engine never asks it about an exit or a position-reducing order.

For a new entry in instrument S by strategy X at time T, using only events FIRST SEEN at or before T:
  1. sources: a mandatory source that is failing or stale at T refuses every new entry (fail closed)
  2. market: an active market-scope event of severity >= market_block_severity refuses every new entry
  3. scheduled: S has a board meeting (results, fund raising, ...) whose restriction window covers T
  4. company: an active event on S with severity >= block_severity, relevance >= min_relevance, not stale on arrival,
     not superseded, refuses the entry (a negative OR positive event: the gate restricts on impact, not on tone)
  5. strategy mode (the strategy's "news" config): "ignore" applies only 1 and 2; "filter" (default) applies 1-4;
     "event_restrict" applies 1-3; "confirm" applies 1-4 AND requires a confirming company event (a category in
     confirm_categories, relevance >= min_relevance) within confirm_hours, else refuses
An event is active from its first-seen time until it expires (published time + the category's decay). Every answer
lists the events and features it used, and the engine writes it to the ledger, so a replay gives the same answers.
"""

import datetime as _dt

NAME = "news"


def _t(s):
    return _dt.datetime.fromisoformat(s) if s else None


class NewsGate:
    name = NAME

    def __init__(self, store, cfg, strategy_cfg=None):
        self.store = store
        self.cfg = cfg
        self.strategy_cfg = strategy_cfg or (lambda sid: None)

    # ---------------------------------------------------------------- helpers

    def _active(self, e, now):
        if e.superseded_by is not None:
            sup = self.store.events.get(e.superseded_by)
            if sup is not None and _t(sup.first_seen_at) <= now:
                return False
        start = _t(e.first_seen_at)
        end = _t(e.expires_at)
        return start <= now and (end is None or now < end) and e.novelty > 0

    def source_problems(self, now):
        """Mandatory sources whose latest health record at or before `now` is not ok (or that never reported)."""
        latest = {}
        for h in self.store.health_log:
            if _t(h["at"]) <= now:
                latest[h["source"]] = h
        out = []
        for name in self.cfg.get("mandatory_sources", []):
            h = latest.get(name)
            if h is None:
                out.append("news source %s has no health record before %s" % (name, now.isoformat(timespec="seconds")))
            elif h["state"] != "ok":
                out.append("news source %s is %s (as of %s)" % (name, h["state"], h["at"]))
            elif (now - _t(h["at"])).total_seconds() > self.cfg.get("health_max_age_seconds", 900):
                out.append("news source %s last reported %s: its health is unknown" % (name, h["at"]))
        return out

    def _window(self, e):
        """A scheduled event's restriction window, or None."""
        if not e.scheduled_for:
            return None
        day = _t(e.scheduled_for)
        before = _dt.timedelta(hours=self.cfg.get("scheduled_before_hours", 18))
        after = _dt.timedelta(hours=self.cfg.get("scheduled_after_hours", 30))
        return day - before, day + after

    # ---------------------------------------------------------------- the gate

    def check(self, order, now):
        """-> (ok, reasons, detail)."""
        self.store.refresh()
        scfg = (self.strategy_cfg(order.strategy) or {}).get("news") or {}
        mode = scfg.get("mode", self.cfg.get("default_mode", "filter"))
        reasons, used = [], []
        if self.cfg.get("mandatory", False):
            reasons += self.source_problems(now)
        for e in self.store.market_events(now):
            if self._active(e, now) and e.severity >= self.cfg.get("market_block_severity", 5):
                reasons.append("market-wide %s (severity %d): %s" % (e.category, e.severity, e.headline[:80]))
                used.append(e)
        sym = order.instrument_id
        events = self.store.for_symbol(sym, now) if mode != "ignore" else []
        for e in events:
            w = self._window(e)
            if w and w[0] <= now <= w[1] and e.superseded_by is None:
                reasons.append("%s scheduled %s (%s): entries restricted %s to %s" % (
                    sym, e.category, e.scheduled_for[:10], w[0].isoformat(timespec="minutes"), w[1].isoformat(timespec="minutes")))
                used.append(e)
        if mode in ("filter", "confirm"):
            for e in events:
                if self._active(e, now) and e.severity >= scfg.get("block_severity", self.cfg.get("block_severity", 4)) \
                        and e.relevance >= self.cfg.get("min_relevance", 0.5) and e.category not in ("board_meeting_scheduled",):
                    reasons.append("%s %s (severity %d, first seen %s): %s" % (sym, e.category, e.severity,
                                                                               e.first_seen_at[11:19], e.headline[:80]))
                    used.append(e)
        if mode == "confirm" and not reasons:
            cats = set(scfg.get("confirm_categories", ["order_contract", "quarterly_results", "earnings_guidance"]))
            horizon = now - _dt.timedelta(hours=scfg.get("confirm_hours", 24))
            conf = [e for e in events if e.category in cats and e.relevance >= self.cfg.get("min_relevance", 0.5)
                    and horizon <= _t(e.first_seen_at) <= now and e.superseded_by is None and e.novelty > 0]
            if not conf:
                reasons.append("no confirming news on %s in the last %sh (%s)" % (sym, scfg.get("confirm_hours", 24),
                                                                                   ", ".join(sorted(cats))))
            used += conf
        detail = {"mode": mode, "events": [{"id": e.event_id, "category": e.category, "severity": e.severity,
                                            "relevance": e.relevance, "first_seen_at": e.first_seen_at,
                                            "synthetic": e.synthetic} for e in used]}
        return (not reasons), reasons, detail

    def context(self, symbol, now):
        """Structured news context for a strategy or a report (read only): the active events on a symbol and the market."""
        return {"symbol": [e.to_dict() for e in self.store.for_symbol(symbol, now) if self._active(e, now)],
                "market": [e.to_dict() for e in self.store.market_events(now) if self._active(e, now)]}
