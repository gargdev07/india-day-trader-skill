"""Effective-dated, segment-specific Indian trading cost engine.

Schedules: "zerodha_nse" (the default, see DEFAULT), "kotak_neo:api" (Kotak Neo through its Trade API) and
"kotak_neo:app" (its app). The statutory rows they share are in config/costs/nse_statutory.json.
The rates live in config/costs/<schedule>.json, each with its segment, side,
effective dates, source and verification grade. The engine picks the rule in
force on the trade date; with no rule it raises instead of guessing.

    from india_quant import costs
    b = costs.order_costs("cash_intraday", date(2026, 10, 30), "buy", 72814.0)
    b.total, b.components                      # rupees, and each charge
    costs.round_trip("futures", date(2026, 5, 4), buy_value=1.6e6, sell_value=1.61e6)

Segments: cash_intraday, cash_delivery, futures, options (options values are
premium values). Slippage and spread are not costs here: the execution model
adds them, so gross and net stay separate.
"""

import datetime as _dt
from dataclasses import dataclass, field

from . import config

SEGMENTS = ("cash_intraday", "cash_delivery", "futures", "options")
COMPONENTS = ("brokerage", "stt", "exchange", "sebi", "stamp", "dp", "gst")
_SCHEDULES = {}
# The schedule used unless one is named. Fix plan B5 makes Kotak Neo through its Trade API ("kotak_neo:api") the research
# default, but ONLY once research/cost_check.py has reconciled a real Kotak contract note to the rupee: until then its
# rows are Kotak's published tariff (secondary), and Rs 0 API brokerage would make every result look better on an
# unverified number. So the default stays the Zerodha schedule (dearer, and the one the research protocol's reconcile
# check is written against); kotak_neo is named explicitly where it is compared (research/RECOST_KOTAK.md).
DEFAULT = "zerodha_nse"
TARGET = "kotak_neo:api"                    # the default after a contract note reconciles


class CostError(ValueError):
    pass


@dataclass(frozen=True)
class Breakdown:
    segment: str
    date: _dt.date
    side: str
    value: float
    components: dict = field(default_factory=dict)

    @property
    def total(self):
        return sum(self.components.values())


def _load_doc(fname):
    doc = config.load("costs/%s.json" % fname)
    config.require(doc, ("rules", "covers_from", "version"), "costs/%s.json" % fname)
    return doc


def schedule(name=None):
    """A schedule by name: "zerodha_nse", "kotak_neo:api", "kotak_neo:app" (a file, and for a broker that prices by
    channel, the channel after the colon). Its rules are its own, its channel's, and every schedule it includes
    (nse_statutory: the charges every broker passes on)."""
    name = name or DEFAULT
    if name not in _SCHEDULES:
        fname, _, channel = name.partition(":")
        doc = dict(_load_doc(fname))
        rules = []
        for inc in doc.get("include") or ():
            rules += _load_doc(inc)["rules"]
        rules += doc["rules"]
        chans = doc.get("channels") or {}
        if chans and not channel:
            raise CostError("costs/%s.json prices by channel: ask for %s" % (
                fname, " or ".join("%s:%s" % (fname, c) for c in sorted(chans))))
        if channel:
            if channel not in chans:
                raise CostError("costs/%s.json has no channel %r (%s)" % (fname, channel, ", ".join(sorted(chans)) or "none"))
            rules += chans[channel]
        for r in rules:
            config.require(r, ("component", "segments", "side", "type", "effective_from", "source", "verified"),
                           "a rule in costs/%s.json" % fname)
            if r["component"] not in COMPONENTS:
                raise CostError("unknown cost component %r" % r["component"])
        _check_no_overlap(rules, name)
        doc["rules"] = rules
        doc["name"] = name
        _SCHEDULES[name] = doc
    return _SCHEDULES[name]


def _check_no_overlap(rules, name):
    """Two rules for the same segment, component and side must never be in force on the same day."""
    seen = {}
    for r in rules:
        lo = _dt.date.fromisoformat(r["effective_from"])
        hi = _dt.date.fromisoformat(r["effective_to"]) if r.get("effective_to") else _dt.date.max
        for seg in r["segments"]:
            for side in (("buy", "sell") if r["side"] == "both" else (r["side"],)):
                for lo2, hi2 in seen.get((seg, r["component"], side), []):
                    if lo <= hi2 and lo2 <= hi:
                        raise CostError("costs/%s.json: overlapping %s rules for %s %s" % (name, r["component"], seg, side))
                seen.setdefault((seg, r["component"], side), []).append((lo, hi))


def _in_force(r, d):
    lo = _dt.date.fromisoformat(r["effective_from"])
    hi = _dt.date.fromisoformat(r["effective_to"]) if r.get("effective_to") else _dt.date.max
    return lo <= d <= hi


def rules_for(segment, d, side, name=None):
    doc = schedule(name)
    if segment not in SEGMENTS:
        raise CostError("unknown segment %r (one of %s)" % (segment, ", ".join(SEGMENTS)))
    if side not in ("buy", "sell"):
        raise CostError("side is buy or sell, not %r" % side)
    if d < _dt.date.fromisoformat(doc["covers_from"]):
        raise CostError("no cost schedule before %s (asked for %s): add dated rules rather than guess"
                        % (doc["covers_from"], d))
    return [r for r in doc["rules"] if segment in r["segments"] and r["side"] in ("both", side) and _in_force(r, d)]


def order_costs(segment, d, side, value, name=None):
    """The charges on one executed order of `value` rupees (premium value for options)."""
    if value < 0:
        raise CostError("order value cannot be negative")
    comps = {c: 0.0 for c in COMPONENTS}
    gst_rules = []
    for r in rules_for(segment, d, side, name):
        t = r["type"]
        if t == "pct":
            comps[r["component"]] += value * r["rate_pct"] / 100
        elif t == "pct_cap":
            comps[r["component"]] += min(r["cap"], value * r["rate_pct"] / 100)
        elif t == "pct_min":
            comps[r["component"]] += max(r["min"], value * r["rate_pct"] / 100) if value > 0 else 0.0
        elif t == "flat":
            comps[r["component"]] += r["amount"] if value > 0 else 0.0
        elif t == "gst":
            gst_rules.append(r)
        else:
            raise CostError("unknown rule type %r" % t)
    for r in gst_rules:
        comps["gst"] += sum(comps[c] for c in r["on"]) * r["rate_pct"] / 100
    return Breakdown(segment, d, side, value, comps)


def round_trip(segment, d, buy_value, sell_value, sell_date=None, name=None):
    """Buy on `d`, sell on `sell_date` (default the same day). -> (total rupees, {component: rupees})."""
    b = order_costs(segment, d, "buy", buy_value, name)
    s = order_costs(segment, sell_date or d, "sell", sell_value, name)
    comps = {c: b.components[c] + s.components[c] for c in COMPONENTS}
    return sum(comps.values()), comps
