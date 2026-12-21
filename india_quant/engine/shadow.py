"""Shadow evaluation: every research strategy, on every forward session, with hypothetical positions in an isolated ledger.

SHADOW ONLY. Nothing here can place an order, touch the paper broker, the engine ledger, a strategy's status, a research
verdict, the experiment registry or a backtest: this module imports none of them for writing. Its own storage is
<engine home>/shadow/ (shadow_ledger.sqlite: the same append-only, hash-chained ledger format, a different file;
warm-up caches; reports/). Shadow trades are hypothetical and are reported apart from actual paper trades.

Candidates: every registered cash strategy evaluated on daily bars (per_stock and cross_sectional), whatever its
status: monitoring a rejected strategy forward is evidence, never an approval (activation.py decides what trades).

Per forward session d (in order, each once):
  universe    the `shadow.universe_size` most traded forward symbols that session (close >= Rs 50), plus every symbol with
              a shadow position. (The research universe, liquid200 on a 63-session median, would need holdout sessions.)
  bars        development warm-up + forward bars through d (warmup.py: never a holdout row; adjustments as of d)
  context     Nifty 50 market filter and closes from the NSE index file (development + forward), industry labels
  positions   shadow positions are executed on d's bar with the same daily-bar model as actual paper trades (ohlc.py):
              pending entries at the open, pending exits at the open, stop and target inside the bar (stop first);
              then time exits, the strategy's exit rule and month-end rebalances are decided at the close for the next open
  signals     per_stock: signal_at on d's completed bar; cross_sectional: select() on the first session of a month.
              Each signal is recorded with its strategy and version, instrument, time, direction, reference price,
              indicator values, rationale, risk (stop, target, holding period), data freshness, whether its look-back
              crosses the holdout gap, and whether it would qualify for paper execution (and why not).
  costs       config/paper/execution.json adverse cost on market fills, india_quant.costs charges on every fill; size from
              shadow.capital x shadow.risk_pct / stop distance, capped at shadow.max_notional; results in R and rupees.
"""

import datetime as _dt
import json
import logging
import math
from pathlib import Path

from .. import calendar as cal
from .. import costs as C
from ..data.atomic import publish_text
from ..paper.ledger import Ledger
from ..strategy import registry
from ..strategy.library import first_sessions_of_month
from . import activation
from . import ohlc
from . import warmup as W

log = logging.getLogger("india_quant.engine")
KINDS = ("per_stock", "cross_sectional")


class ShadowState:
    def __init__(self):
        self.sessions = {}
        self.open = {}            # "strategy|symbol" -> position
        self.pending = {}         # "strategy|symbol" -> pending entry
        self.closed = []
        self.signals = 0
        self.by_strategy = {}

    def apply(self, e):
        p, k = e["payload"], e["kind"]
        s = self.by_strategy.setdefault(p.get("strategy"), {"signals": 0, "qualifying": 0, "gap_flagged": 0, "rejected": {},
                                                            "trades": 0, "sum_r": 0.0, "net": 0.0, "wins": 0, "costs": 0.0}) \
            if p.get("strategy") else None
        if k == "shadow_signal":
            self.signals += 1
            s["signals"] += 1
            s["qualifying"] += 1 if p["qualifies_for_paper"] else 0
            s["gap_flagged"] += 1 if p["lookback_crosses_holdout_gap"] else 0
            if p.get("taken"):
                self.pending[p["key"]] = p
        elif k == "shadow_rejected":
            s["rejected"][p["reason_class"]] = s["rejected"].get(p["reason_class"], 0) + p.get("count", 1)
        elif k == "shadow_entry":
            self.pending.pop(p["key"], None)
            self.open[p["key"]] = p
        elif k == "shadow_entry_dropped":
            self.pending.pop(p["key"], None)
        elif k == "shadow_exit_pending":
            if p["key"] in self.open:
                self.open[p["key"]]["exit_pending"] = p["reason"]
        elif k == "shadow_exit":
            pos = self.open.pop(p["key"], None)
            self.closed.append(p)
            s["trades"] += 1
            s["sum_r"] += p["r_net"]
            s["net"] += p["net"]
            s["costs"] += p["costs"]
            s["wins"] += 1 if p["net"] > 0 else 0
            del pos
        elif k == "shadow_bars_held":
            if p["key"] in self.open:
                self.open[p["key"]]["bars_held"] = p["bars_held"]
        elif k == "shadow_session_done":
            self.sessions[p["date"]] = p


def candidates():
    out = {}
    for key in registry.keys():
        impl = registry.REGISTRY[key]()
        d = impl.definition
        if getattr(impl, "HOLD_WHILE_SELECTED", False):
            continue        # momentum v2 (fix plan B9): no forward book until a family passes; its rules are not this loop's
        if d.kind in KINDS and d.timeframe == "daily":
            # EVERY version is evaluated (found 16 Nov 2026: one entry per id kept only the newest version, so a second
            # version silently replaced the first under the first's name). Version 1 keeps the bare id, the key its
            # ledger history already uses; a later version is "id@version".
            out[d.id if d.version == "1" else key] = impl
    return out


class ShadowEvaluator:
    def __init__(self, home, data_root, cfg, status_fn=None):
        self.dir = Path(home) / "shadow"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.data_root = Path(data_root)
        self.cfg = cfg
        self.scfg = cfg["shadow"]
        self.exec = __import__("india_quant.config", fromlist=["load"]).load("paper/execution.json")
        self.status_fn = status_fn or registry.execution_status
        self.ledger = Ledger(self.dir / "shadow_ledger.sqlite")
        self.state = ShadowState()
        for e in self.ledger.events():
            self.state.apply(e)
        self.strategies = candidates()
        self.guard = W.HoldoutGuard()
        self.n_bars = W.warmup_bars(self.strategies.values())
        self.cache = W.BarsCache(self.dir)

    def close(self):
        self.ledger.close()

    def _rec(self, now, event_kind, **payload):
        e = self.ledger.append(cal.to_ist(now).isoformat(), event_kind, payload)
        self.state.apply(e)
        return e

    # ---------------------------------------------------------------- data

    def universe(self, d):
        import pyarrow.compute as pc
        import pyarrow.parquet as pq
        t = pq.read_table(self.data_root / "processed" / "cash_eq_adjusted.parquet", columns=["date", "symbol", "close_raw", "volume"],
                          filters=[("date", "=", d)])
        self.guard.check_dates(set(t["date"].to_pylist()), "universe read")
        tv = pc.multiply(t["close_raw"], pc.cast(t["volume"], "double"))
        rows = sorted(((v, s) for s, v, c in zip(t["symbol"].to_pylist(), tv.to_pylist(), t["close_raw"].to_pylist())
                       if c is not None and c >= 50 and v), reverse=True)
        top = [s for _, s in rows[:self.scfg["universe_size"]]]
        held = {k.split("|")[1] for k in list(self.state.open) + list(self.state.pending)}
        return sorted(set(top) | held)

    def _industry(self):
        try:
            from ..data.store import RawStore
            from ..research import data as RD
            return RD.read_industry(RawStore(self.data_root))[0]
        except Exception:
            return {}

    # ---------------------------------------------------------------- one session

    def evaluate(self, d, freshness=None):
        """Evaluate forward session d (once). -> the session's shadow report."""
        if d.isoformat() in self.state.sessions:
            return {"session": str(d), "skipped": "already evaluated"}
        if d < self.guard.p["forward_from"]:
            raise W.HoldoutAccess("shadow evaluation of %s: before the forward period" % d)
        t_close = _dt.datetime.combine(d, _dt.time(15, 29), cal.ist())
        t_open = _dt.datetime.combine(d, _dt.time(9, 15), cal.ist())
        uni = self.universe(d)
        dev = self.cache.load_or_build(self.data_root, uni, self.n_bars, self.guard)
        fwd = W.read_forward(self.data_root, uni, d, self.guard)
        bars = W.bars_at(dev, fwd)
        index = W.read_index(self.data_root, forward_before=d + _dt.timedelta(days=1), guard=self.guard)
        ctx = W.context(index, self._industry())
        fwd_sessions = sorted({b["d"] for bl in fwd.values() for b in bl})
        freshness = dict(freshness or {}, index_last=str(index[-1]["d"]) if index else None,
                         index_current=bool(index and index[-1]["d"] == d), forward_sessions=len(fwd_sessions))
        active = activation.evaluate(self.cfg, None, self.status_fn)
        report = {"session": str(d), "universe": len(uni), "freshness": freshness, "strategies": {}}
        # 1. existing shadow positions and pending entries/exits on today's bar
        self._manage(d, bars, t_open, t_close, report, ctx)
        # 2. signals
        rebalance = d in set(first_sessions_of_month(fwd_sessions))
        for sid, s in sorted(self.strategies.items()):
            r = {"kind": s.definition.kind, "evaluated": 0, "signals": 0, "qualifying": 0, "rejected": {}}
            try:
                if s.definition.kind == "per_stock":
                    self._per_stock(sid, s, d, bars, ctx, uni, active, freshness, t_close, r)
                elif rebalance:
                    self._cross(sid, s, d, bars, ctx, uni, active, freshness, t_close, r)
                else:
                    r["note"] = "not a rebalance session (first forward session of a month)"
            except Exception as err:                       # one strategy failing never stops the others
                r["error"] = "%s: %s" % (type(err).__name__, err)
                log.exception("shadow %s on %s", sid, d)
            for cls, n in r["rejected"].items():
                self._rec(t_close, "shadow_rejected", strategy=sid, session=str(d), reason_class=cls, count=n)
            report["strategies"][sid] = r
        report["open_shadow_positions"] = len(self.state.open)
        report["pending_shadow_entries"] = len(self.state.pending)
        report["forward_statistics"] = self.statistics()
        self._rec(t_close, "shadow_session_done", date=str(d), universe=len(uni),
                  signals=sum(r["signals"] for r in report["strategies"].values()),
                  qualifying=sum(r["qualifying"] for r in report["strategies"].values()))
        d_dir = self.dir / "reports"
        d_dir.mkdir(exist_ok=True)
        text = json.dumps(report, indent=1, default=str)
        publish_text(d_dir / ("%s.json" % d), text)
        publish_text(d_dir / "latest.json", text)
        return report

    def _qualifies(self, sid, gap, active):
        why = list(active.get(sid.split("@")[0], {}).get("reasons", ["not registered"]))
        if gap:
            why.append("look-back crosses the holdout gap (development warm-up to forward data)")
        return not why, why

    def _record_signal(self, sid, s, sym, d, t_close, sig_obj, bl, i, req, plan, active, freshness, r, direction="BUY",
                       reference=None, features=None, reason=None, filter_gap=False):
        gap = W.gap_in_lookback(bl, i, req, self.guard.p["forward_from"]) or bool(filter_gap)
        ok, why = self._qualifies(sid, gap, active)
        key = "%s|%s" % (sid, sym)
        taken = key not in self.state.open and key not in self.state.pending
        ref = reference if reference is not None else bl[i]["c"]
        dist = getattr(plan, "stop_distance", None)
        self._rec(t_close, "shadow_signal", key=key, strategy=sid, version=s.definition.version, kind=s.definition.kind,
                  instrument=sym, signal_ts=t_close.isoformat(), session=str(d), direction=direction, reference_price=round(ref, 4),
                  indicators=_clean(features if features is not None else getattr(sig_obj, "features", {})),
                  rationale=reason or getattr(sig_obj, "reason", ""),
                  risk={"stop_distance": dist, "stop_pct": round(100 * dist / ref, 3) if dist else None,
                        "target_r": getattr(plan, "target_r", None), "max_bars": getattr(plan, "max_bars", None)},
                  freshness=freshness, lookback_bars=req, lookback_crosses_holdout_gap=gap,
                  qualifies_for_paper=ok, not_qualifying_because=why, taken=taken,
                  stop=round(ref - dist, 4) if dist else None, target=round(ref + plan.target_r * dist, 4)
                  if dist and getattr(plan, "target_r", None) else None, signal_index_date=str(bl[i]["d"]))
        r["signals"] += 1
        r["qualifying"] += 1 if ok else 0
        if not taken:
            r["rejected"]["already holding or pending"] = r["rejected"].get("already holding or pending", 0) + 1

    def _per_stock(self, sid, s, d, bars, ctx, uni, active, freshness, t_close, r):
        for sym in uni:
            x = W.evaluate_per_stock(s, bars.get(sym) or [], d, ctx, self.guard.p["forward_from"])     # shared with the actual path
            if x["status"] == "no_bar":
                r["rejected"]["no bar on the session"] = r["rejected"].get("no bar on the session", 0) + 1
                continue
            if x["status"] == "insufficient":
                r["rejected"]["insufficient history"] = r["rejected"].get("insufficient history", 0) + 1
                continue
            r["evaluated"] += 1
            if x["signal"] is None:
                continue
            self._record_signal(sid, s, sym, d, t_close, x["signal"], x["window"], x["i"], x["req"], x["plan"], active, freshness, r,
                                filter_gap=x["gap"])

    def _cross(self, sid, s, d, bars, ctx, uni, active, freshness, t_close, r):
        req = W.required_bars(s)
        snap = {}
        for sym in uni:
            bl = bars.get(sym) or []
            if not bl or bl[-1]["d"] != d or len(bl) < req:
                r["rejected"]["no bar or insufficient history"] = r["rejected"].get("no bar or insufficient history", 0) + 1
                continue
            bl = bl[-(req + 5):]
            snap[sym] = (len(bl) - 1, bl, s.prepare(bl, ctx))
        r["evaluated"] = len(snap)
        watched, seen = W.watch_market_filter(ctx)             # the market filter's 200-session window is look-back too
        picks = list(s.select(d, snap, watched))
        filter_gap = seen.used and W.market_filter_crosses_gap(ctx, d, self.guard.p["forward_from"])
        for sig in picks:
            i, bl, f = snap[sig.instrument]
            plan = s.exit_plan(i, bl, f, ctx)
            self._record_signal(sid, s, sig.instrument, d, t_close, sig, bl, i, req, plan, active, freshness, r,
                                filter_gap=filter_gap)

    # ---------------------------------------------------------------- hypothetical positions

    def _size(self, entry, dist):
        if not dist or dist <= 0:
            return 0
        q = math.floor(self.scfg["capital"] * self.scfg["risk_pct"] / 100.0 / dist)
        return max(0, min(q, math.floor(self.scfg["max_notional"] / entry)))

    def _cost(self, d, side, value):
        return C.order_costs("cash_delivery", d, side, value).total

    def _manage(self, d, bars, t_open, t_close, report, ctx=None):
        ex = self.exec
        for key, p in list(self.state.pending.items()):
            sid, sym = key.split("|")
            bl = bars.get(sym) or []
            bar = bl[-1] if bl and bl[-1]["d"] == d else None
            if bar is None or ohlc.bar_problem(bar["o"], bar["h"], bar["l"], bar["c"]):
                continue                                    # no usable bar: the entry waits for the next session
            px = ohlc.adverse(bar["o"], "BUY", ex)
            dist = p["risk"]["stop_distance"]
            qty = self._size(px, dist)
            if qty <= 0:
                self._rec(t_open, "shadow_entry_dropped", key=key, strategy=sid, reason="sized to zero")
                continue
            stop = px - dist if dist else None
            target = px + p["risk"]["target_r"] * dist if dist and p["risk"].get("target_r") else None
            self._rec(t_open, "shadow_entry", key=key, strategy=sid, instrument=sym, date=str(d), price=px, qty=qty,
                      costs=round(self._cost(d, "buy", px * qty), 2), stop=stop, target=target, risk_per_unit=dist,
                      max_bars=p["risk"].get("max_bars"), signal_session=p["session"], signal_index_date=p["signal_index_date"],
                      kind=p["kind"], bars_held=0)
        for key, p in list(self.state.open.items()):
            sid, sym = key.split("|")
            bl = bars.get(sym) or []
            bar = bl[-1] if bl and bl[-1]["d"] == d else None
            if bar is None or ohlc.bar_problem(bar["o"], bar["h"], bar["l"], bar["c"]):
                continue
            ob = (bar["o"], bar["h"], bar["l"], bar["c"])
            if p.get("exit_pending"):
                self._close(key, p, d, t_open, ohlc.adverse(bar["o"], "SELL", ex), p["exit_pending"])
                continue
            if p["date"] != str(d):                         # entered today: its stop/target apply from the open on
                pass
            levels = [("target", p["target"])] if p.get("target") else []
            dec = ohlc.long_exit(p.get("stop"), levels, ob, ex)
            if dec:
                name, px, note = dec[0]
                self._close(key, p, d, t_close if not note.startswith(("gap", "opened")) else t_open, px, "%s: %s" % (name, note))
                continue
            held = (p.get("bars_held") or 0) + (0 if p["date"] == str(d) else 1)
            self._rec(t_close, "shadow_bars_held", key=key, strategy=sid, bars_held=held)
            why = None
            if p.get("max_bars") and held >= p["max_bars"]:
                why = "time: held %d sessions (limit %d)" % (held, p["max_bars"])
            else:
                s = self.strategies.get(sid)
                why = self._exit_rule(s, p, bl, ctx)
            if why:
                self._rec(t_close, "shadow_exit_pending", key=key, strategy=sid, reason=why)
        if d in set(first_sessions_of_month(sorted({b["d"] for bl in bars.values() for b in bl if b["d"] >= self.guard.p["forward_from"]}))):
            for key, p in list(self.state.open.items()):
                if p["kind"] == "cross_sectional" and p["date"] != str(d) and not p.get("exit_pending"):
                    self._rec(t_close, "shadow_exit_pending", key=key, strategy=key.split("|")[0], reason="monthly rebalance")

    def _exit_rule(self, s, p, bl, ctx=None):
        """Shared with the actual path (warmup.exit_rule_due), with the session's context as research passes it (it was {})."""
        try:
            return "the strategy's exit rule" if W.exit_rule_due(s, bl, p.get("signal_index_date"), ctx or {}) else None
        except Exception:
            return None

    def _close(self, key, p, d, when, px, why):
        qty = p["qty"]
        cost = self._cost(d, "sell", px * qty)
        gross = (px - p["price"]) * qty
        costs = p["costs"] + cost
        net = gross - costs
        risk = (p["risk_per_unit"] or 0) * qty
        self._rec(when, "shadow_exit", key=key, strategy=key.split("|")[0], instrument=p["instrument"], date=str(d), price=px,
                  qty=qty, entry=p["price"], entry_date=p["date"], reason=why, gross=round(gross, 2), costs=round(costs, 2),
                  net=round(net, 2), r_net=round(net / risk, 4) if risk else 0.0)

    # ---------------------------------------------------------------- views

    def statistics(self):
        out = {}
        for sid in self.strategies:
            s = self.state.by_strategy.get(sid) or {"signals": 0, "qualifying": 0, "gap_flagged": 0, "rejected": {}, "trades": 0,
                                                    "sum_r": 0.0, "net": 0.0, "wins": 0, "costs": 0.0}
            out[sid] = {"status": self.status_fn(sid), "signals": s["signals"], "qualifying_for_paper": s["qualifying"],
                        "gap_flagged": s["gap_flagged"], "rejected": s["rejected"], "closed_trades": s["trades"],
                        "sum_r_net": round(s["sum_r"], 3), "avg_r_net": round(s["sum_r"] / s["trades"], 3) if s["trades"] else None,
                        "win_rate": round(s["wins"] / s["trades"], 3) if s["trades"] else None, "net_inr": round(s["net"], 2),
                        "costs_inr": round(s["costs"], 2),
                        "open": sum(1 for k in self.state.open if k.startswith(sid + "|")),
                        "pending": sum(1 for k in self.state.pending if k.startswith(sid + "|"))}
        return out

    def summary(self):
        return {"label": "SHADOW (hypothetical; never orders, never the paper broker)", "strategies_evaluated": len(self.strategies),
                "sessions": sorted(self.state.sessions), "signals_total": self.state.signals,
                "open_positions": len(self.state.open), "closed_trades": len(self.state.closed),
                "ledger": str(self.dir / "shadow_ledger.sqlite"), "ledger_events": self.ledger.seq, "by_strategy": self.statistics()}


def _clean(d):
    out = {}
    for k, v in (d or {}).items():
        if isinstance(v, float):
            out[k] = None if v != v else round(v, 6)
        elif isinstance(v, (int, str, bool)) or v is None:
            out[k] = v
        else:
            out[k] = str(v)
    return out
