"""The forward paper runtime: each newly completed NSE session, from the validated end-of-day data, through the engine.

    python -m india_quant.engine session --data-root ../qdata        # every eligible session not yet processed, then stop
    python -m india_quant.engine start --forward --data-root ../qdata # the same, as a background service polling for new data

For each pending session d (in date order):
  1. eligible: on or after the protocol's forward_paper_from (development and holdout sessions are never read), on or
     before the NSE watermark (<data>/processed/manifest.json complete_through, which the daily run advances only once a
     session is complete and validated), present in the processed cash data, and after the last session processed here;
  2. freshness: cash (and, for the record, each NSE index) must reach d; a session that is not fully there waits;
  3. instruments: the loaded strategies' own lists, every instrument with an open position, and for research strategies
     (none is approved today) the forward-period symbols with enough traded value;
  4. events: ReplaySource (OPEN 09:15 with unknown volume, then the CLOSE bar with the session's volume); research
     strategies get only forward-period history, so long look-backs fill in as the forward period grows;
  5-8. the engine: strategies, both risk layers, orders, paper fills, and the exit manager for every open position;
  9. reconciliation of positions, cash and fills;
  10. a machine-readable report: <home>/reports/sessions/<d>.json and <home>/reports/latest_session.json, and an
      engine_session_done record (so the session is never processed twice).

EOD, not streaming: an order decided on a session's CLOSE print can fill at the earliest on the next session's CLOSE
print, because the OPEN print carries no volume and no intraday path is invented. A streaming adapter (events.LiveFeed)
would fill on real intraday prints instead; nothing here pretends to be one.
"""

import datetime as _dt
import json
import logging
from pathlib import Path

from .. import calendar as cal
from ..data.atomic import publish_text
from . import exposure as X
from .events import ReplaySource

log = logging.getLogger("india_quant.engine")

EXECUTION_MODEL = ("Daily-bar model (india_quant/engine/ohlc.py): one completed bar per session and instrument. Entries decided "
                   "on a session fill at the NEXT session's open + adverse cost; market exits at the open; a protective stop at "
                   "the open when the open is at or below it (a gap), else at the stop when the low reaches it; a target at the "
                   "open when the open is at or above it, else at the target when the high reaches it; the stop first when "
                   "both are touched; a trailing stop raised from a completed session applies from the next one; size "
                   "limited to participation_pct of the previous session's volume; costs from india_quant.costs. "
                   "No intraday path is invented. Not a streaming feed.")


class ForwardRuntime:
    def __init__(self, engine, data_root, shadow=None):
        self.e = engine
        self.root = Path(data_root)
        self.shadow = shadow                   # shadow.ShadowEvaluator, or None (cfg shadow.enabled false)
        from ..research import data as RD
        from ..research import runner as R
        self.protocol = R.load_protocol()[0]
        self.forward_from = RD.periods(self.protocol)["forward"][0]

    # ---------------------------------------------------------------- what is there

    def manifest(self):
        p = self.root / "processed" / "manifest.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}

    def _cash_dates(self, first):
        import pyarrow.parquet as pq
        p = self.root / "processed" / "cash_eq_adjusted.parquet"
        if not p.exists():
            return []
        t = pq.read_table(p, columns=["date"], filters=[("date", ">=", first)])
        return sorted(set(t["date"].to_pylist()))

    def last_done(self):
        return max(self.e.state.sessions) if self.e.state.sessions else None

    def pending(self, through=None):
        """-> ([session dates to run], notes)."""
        notes = []
        wm = self.manifest().get("complete_through")
        if not wm:
            return [], ["no NSE watermark (processed/manifest.json): the daily run has not completed a session"]
        wm = _dt.date.fromisoformat(wm)
        if through:
            wm = min(wm, through)
        last = self.last_done()
        first = self.forward_from if last is None else max(self.forward_from, _dt.date.fromisoformat(last) + _dt.timedelta(days=1))
        days = [d for d in self._cash_dates(first) if d <= wm]
        if not days:
            notes.append("no new session after %s up to the watermark %s" % (last or "the forward start", wm))
        return days, notes

    def freshness(self, d):
        man = self.manifest()
        ds = man.get("datasets") or {}
        out = {"watermark": man.get("complete_through"), "cash": ds.get("cash"), "index_nifty50": ds.get("index_nifty50"),
               "index_niftybank": ds.get("index_niftybank"), "problems": []}
        if not ds.get("cash") or ds["cash"] < d.isoformat():
            out["problems"].append("cash data ends %s, before the session %s" % (ds.get("cash"), d))
        for k in ("index_nifty50", "index_niftybank"):
            if ds.get(k) and ds[k] < d.isoformat():
                out["problems"].append("%s ends %s (strategies needing it signal nothing that session)" % (k, ds[k]))
        out["fresh"] = not any(p.startswith("cash") for p in out["problems"])
        return out

    def instruments(self, d):
        import pyarrow.compute as pc
        import pyarrow.parquet as pq
        out = set(self.e.broker.state.open_positions())
        for s in self.e.strategies.values():
            if (s.cfg or {}).get("instruments"):
                out |= set(s.cfg["instruments"])
        if any(not s.test for s in self.e.strategies.values()):          # research strategies: liquid forward symbols
            t = pq.read_table(self.root / "processed" / "cash_eq_adjusted.parquet", columns=["date", "symbol", "close_raw", "volume"],
                              filters=[("date", "=", d)])
            tv = pc.multiply(t["close_raw"], pc.cast(t["volume"], "double"))
            keep = pc.greater_equal(tv, self.e.cfg["forward"]["min_traded_value"])
            out |= set(pc.filter(t["symbol"], keep).to_pylist())
        return sorted(out)

    def prime_histories(self, d, symbols):
        """Research strategies get, for session d, exactly what shadow evaluation reads (warmup.py): the development
        warm-up (the same cached file, the same length), forward bars through d adjusted as of d, and the context of the
        NSE index (v19) read through d with industry labels. Never a holdout row (HoldoutGuard), never a bar after d. The
        holdout year stays a hole: a look-back that crosses it is deferred by the strategy, not bridged."""
        reg = [s for s in self.e.strategies.values() if not s.test and hasattr(s, "bars")]
        if not reg or not symbols:
            return
        from . import warmup as W
        from .shadow import candidates
        guard = W.HoldoutGuard()
        dev = W.BarsCache(self.e.home / "shadow").load_or_build(self.root, symbols, W.warmup_bars(candidates().values()), guard)
        fwd = W.read_forward(self.root, symbols, d, guard)
        bars = W.bars_at(dev, fwd)
        index = W.read_index(self.root, forward_before=d + _dt.timedelta(days=1), guard=guard)
        ctx = W.context(index, self.industry())
        for s in reg:
            s.bars = {k: list(v) for k, v in bars.items()}
            s.context = ctx

    def industry(self):
        """Symbol -> industry, for research strategies' orders (the broker refuses a cash entry whose sector is unknown).
        Read once, only when a research strategy is loaded; unreadable: empty, and those entries stay refused."""
        if getattr(self, "_industry", None) is None:
            self._industry = {}
            if any(not s.test for s in self.e.strategies.values()):
                try:
                    from ..data.store import RawStore
                    from ..research import data as RD
                    self._industry = dict(RD.read_industry(RawStore(self.root))[0])
                except Exception as err:
                    log.warning("no industry map for research strategies' sectors: %s", err)
        return self._industry

    # ---------------------------------------------------------------- one session

    def validate_bars(self, d, symbols):
        """Missing instruments and unusable bars of the session (never filled in: a missing bar defers execution)."""
        import pyarrow.parquet as pq
        from .ohlc import bar_problem
        t = pq.read_table(self.root / "processed" / "cash_eq_adjusted.parquet", columns=["date", "symbol", "open", "high", "low", "close"],
                          filters=[("date", "=", d), ("symbol", "in", symbols)]) if symbols else None
        rows = t.to_pylist() if t is not None else []
        have = {r["symbol"] for r in rows}
        bad = {r["symbol"]: bar_problem(r["open"], r["high"], r["low"], r["close"]) for r in rows}
        prefix = self.e.cfg["risk"]["test_instrument_prefix"]
        absent = sorted(set(symbols) - have)
        return {"instruments_requested": len(symbols), "missing": [x for x in absent if not x.startswith(prefix)],
                "test_instruments_not_in_nse_data": [x for x in absent if x.startswith(prefix)],
                "invalid": {k: v for k, v in bad.items() if v}, "valid": not any(bad.values())}

    def run_session(self, d):
        e = self.e
        fresh = self.freshness(d)
        if not fresh["fresh"]:
            return {"session": str(d), "skipped": True, "data": fresh}
        # shadow evaluation first, in its own ledger: a shadow failure never stops actual paper trading
        shadow_report = None
        if self.shadow is not None:
            try:
                shadow_report = self.shadow.evaluate(d, fresh)
            except Exception as err:
                e._error(e.clock.now(), "shadow evaluation of %s" % d, err)
                shadow_report = {"error": "%s: %s" % (type(err).__name__, err)}
        activation_table = e.activation(_dt.datetime.combine(d, _dt.time(9, 0), cal.ist()))
        before = {"fills": sum(1 for _ in e.broker.ledger.events("fill")), "orders": set(e.state.orders), "signals": set(e.state.signals),
                  "rejected": e.state.rejected_events, "events": len(e.state.events)}
        symbols = self.instruments(d)
        self.prime_histories(d, symbols)
        validation = self.validate_bars(d, symbols)
        results = []
        events = list(ReplaySource(self.root, symbols, d, d, protocol=self.protocol, sectors=dict(self.industry(), **e.sectors),
                                   mode="bar"))
        # phase by phase: every bar's open (09:15 marks, decisions and fills), then every bar's inside (15:29 marks), then
        # exits and strategies: no 09:15 decision sees a 15:29 price, and none depends on the order of the instruments
        e.mark_session(events, "open")
        first = {ev.event_id: e.phase(ev, "open") for ev in events}
        # every held instrument at its close before any 15:29 decision (a limit entry reached inside a bar, then exits and
        # strategies): the same marks whatever the order of the instruments, and on a session resumed after a restart,
        # where the phases already recorded are not run (and so do not mark) again
        e.mark_session(events, "close")
        for ev in events:
            if first[ev.event_id].get("accepted"):
                e.phase(ev, "intra")
        for ev in events:
            results.append(e.process(ev) if first[ev.event_id].get("accepted") else first[ev.event_id])
        # a session is done only when every event was processed in its turn: a refusal for chronology, or an event left
        # incomplete, fails the session (recorded, retried, held back after repeated failures), it is never marked done
        from .engine import CHRONOLOGY
        undone = ["%s: %s" % (r.get("event"), r.get("incomplete") or r.get("reason")) for r in results
                  if r.get("incomplete") or (not r.get("accepted") and (r.get("reason") or "").startswith(CHRONOLOGY))]
        if undone:
            raise RuntimeError("session %s not completed: %s" % (d, "; ".join(undone[:5])))
        now = _dt.datetime.combine(d, _dt.time(15, 29), cal.ist())
        e.close_session(now)                     # the equity peak drawdown is measured from
        problems = e.reconcile()
        report = self.report(d, fresh, symbols, results, before, problems)
        report["data_validation"] = validation
        report["activation"] = {k: v for k, v in activation_table.items() if v["kind"] in ("per_stock", "cross_sectional")}
        report["active_strategies"] = sorted(k for k, v in activation_table.items() if v["active"])
        report["shadow"] = ({"label": "SHADOW (hypothetical)", "universe": shadow_report.get("universe"),
                             "signals": sum(x["signals"] for x in (shadow_report.get("strategies") or {}).values()),
                             "qualifying_for_paper": sum(x["qualifying"] for x in (shadow_report.get("strategies") or {}).values()),
                             "report": "shadow/reports/%s.json" % d, "error": shadow_report.get("error")}
                            if shadow_report else None)
        e.record(now, "engine_session_done", date=str(d), events=report["events"], signals=len(report["signals"]),
                 orders=len(report["orders"]), fills=len(report["fills"]), reconcile_problems=problems,
                 report="reports/sessions/%s.json" % d)
        self.write(report)
        log.info("session %s: %d events, %d signals, %d orders, %d fills, reconciliation %s", d, report["events"]["accepted"],
                 len(report["signals"]), len(report["orders"]), len(report["fills"]), problems or "clean")
        return report

    def run_pending(self, through=None, on_report=None):
        """Every pending session in order. A session that raises is recorded (engine_session_failed), not marked done, and
        retried on the next poll; after forward.max_session_failures it is held back (health degraded) until an operator
        looks. A later session never runs before an earlier one."""
        days, notes = self.pending(through)
        out = []
        limit = self.e.cfg["forward"].get("max_session_failures", 3)
        for d in days:
            fails = self.e.state.session_failures.get(str(d), 0)
            if fails >= limit:
                notes.append("session %s failed %d times: held back until an operator resolves it" % (d, fails))
                break
            try:
                out.append(self.run_session(d))
            except Exception as err:
                import traceback
                self.e.record(self.e.clock.now(), "engine_session_failed", date=str(d), error="%s: %s" % (type(err).__name__, err),
                              trace=traceback.format_exc(limit=5)[-1500:])
                log.exception("forward session %s failed", d)
                notes.append("session %s failed: %s" % (d, err))
                break
            keep_running = on_report(out[-1]) if on_report is not None else True
            if out[-1].get("skipped") or keep_running is False:
                break
        return out, notes

    # ---------------------------------------------------------------- the report

    def report(self, d, fresh, symbols, results, before, problems):
        e = self.e
        fills = [f["payload"] for f in e.broker.ledger.events("fill")][before["fills"]:]
        orders = [o for oid, o in e.state.orders.items() if oid not in before["orders"]]
        sigs = [s for sid, s in e.state.signals.items() if sid not in before["signals"]]
        return {"report": "india_quant paper engine: forward session", "session": str(d),
                "generated_at": _dt.datetime.now(cal.ist()).isoformat(), "execution_model": EXECUTION_MODEL,
                "data": fresh, "instruments": symbols,
                "events": {"accepted": sum(1 for r in results if r.get("accepted")),
                           "refused": sum(1 for r in results if not r.get("accepted")),
                           "refusals": [r.get("reason") for r in results if not r.get("accepted")][:20]},
                "signals": [{k: s.get(k) for k in ("signal_id", "strategy", "instrument_id", "side", "qty", "reason", "test")} for s in sigs],
                "orders": [{"order_id": o.order_id, "role": o.role, "condition": o.condition, "instrument": o.instrument_id,
                            "side": o.side, "type": o.order_type, "qty": o.qty, "filled": o.filled, "avg": o.avg_price,
                            "state": o.state, "test": o.test} for o in orders],
                "fills": fills, "monitor": monitor(e), "reconciliation": {"problems": problems, "clean": not problems}}

    def write(self, report):
        d = self.e.home / "reports" / "sessions"
        d.mkdir(parents=True, exist_ok=True)
        text = json.dumps(report, indent=1, default=str)
        publish_text(d / ("%s.json" % report["session"]), text)
        publish_text(self.e.home / "reports" / "latest_session.json", text)


def shadow_summary(home):
    """The shadow ledger's summary, read-only (None when there is none). Kept apart from every actual-trading number."""
    p = Path(home) / "shadow" / "shadow_ledger.sqlite"
    if not p.exists():
        return None
    from ..paper.ledger import Ledger
    from .shadow import ShadowState
    led = Ledger(p)
    try:
        st = ShadowState()
        for ev in led.events():
            st.apply(ev)
    finally:
        led.close()
    by = {}
    for sid, s in st.by_strategy.items():
        if sid is None:
            continue
        by[sid] = {"signals": s["signals"], "qualifying_for_paper": s["qualifying"], "gap_flagged": s["gap_flagged"],
                   "rejection_reasons": s["rejected"], "closed_trades": s["trades"], "sum_r_net": round(s["sum_r"], 3),
                   "avg_r_net": round(s["sum_r"] / s["trades"], 3) if s["trades"] else None,
                   "win_rate": round(s["wins"] / s["trades"], 3) if s["trades"] else None, "net_inr": round(s["net"], 2),
                   "costs_inr": round(s["costs"], 2)}
    return {"label": "SHADOW: hypothetical positions in an isolated ledger; never orders, never the paper broker",
            "sessions_evaluated": len(st.sessions), "last_session": max(st.sessions) if st.sessions else None,
            "signals": st.signals, "open_positions": len(st.open), "pending_entries": len(st.pending), "closed_trades": len(st.closed),
            "by_strategy": by}


def data_status(data_root, e):
    if not data_root:
        return None
    root = Path(data_root)
    man_p = root / "processed" / "manifest.json"
    man = json.loads(man_p.read_text(encoding="utf-8")) if man_p.exists() else {}
    ds = man.get("datasets") or {}
    last = max(e.state.sessions) if e.state.sessions else None
    rep_p = e.home / "reports" / "latest_session.json"
    rep = json.loads(rep_p.read_text(encoding="utf-8")) if rep_p.exists() else {}
    return {"last_nse_session": man.get("complete_through"), "cash": ds.get("cash"), "futures": ds.get("futures"),
            "index_nifty50": ds.get("index_nifty50"), "index_niftybank": ds.get("index_niftybank"),
            "engine_last_session": last, "sessions_behind": None if not (last and man.get("complete_through")) else
            int(man["complete_through"] > last),
            "last_session_validation": rep.get("data_validation"), "session_failures": dict(e.state.session_failures)}


def monitor(e, now=None, data_root=None):
    """Operational state, machine-readable: health, sessions, freshness, positions, orders, protective exits, P&L, risk
    utilization, kill switch, reconciliation and the last successful recovery."""
    snap = e.snapshot(now)
    problems = e.reconcile()
    managed = snap["managed_positions"]
    unprotected = [pid for pid, m in managed.items() if not m["protected"]]
    alerts = [a for m in managed.values() for a in m["alerts"]]
    ok_rec = [r for r in e.state.recoveries if not r.get("reconcile_problems")]
    health = "halted" if snap["halted"] else ("degraded" if problems or unprotected or alerts else "ok")
    last_session = max(e.state.sessions) if e.state.sessions else None
    last_event = max(e.state.last_ts.values()) if e.state.last_ts else None
    from . import activation as A
    table = A.evaluate(e.cfg, e.state.disabled, e.status_fn)
    cash_kinds = ("per_stock", "cross_sectional")
    unresolved = [pid for pid, m in managed.items() if m.get("unresolved_exit")]
    held = [d for d, n in e.state.session_failures.items() if n >= e.cfg["forward"].get("max_session_failures", 3)
            and d not in e.state.sessions]
    if unresolved or held:
        health = "degraded" if health == "ok" else health
    strategies = {"registered": len(table), "registered_cash_daily": sum(1 for v in table.values() if v["kind"] in cash_kinds),
                  "approved": sorted(k for k, v in table.items() if v["approved"]),
                  "paper_enabled": list(e.cfg.get("paper_enabled", [])), "active": sorted(k for k, v in table.items() if v["active"]),
                  "disabled": dict(e.state.disabled),
                  "test_strategies": sorted(k for k, v in e.strategies.items() if v.test),
                  "activation_events": [dict(v) for v in e.state.activation.values()],
                  "note": "zero active research strategies is a normal state: nothing is approved"}
    trading = {"label": "ACTUAL paper trading (the paper broker's ledger)", "positions": snap["positions"],
               "pending_orders": snap["open_orders"],
               "protective_stops": {pid: [x for x in m["working_exits"] if x["condition"] == "stop"] for pid, m in managed.items()},
               "targets": {pid: m.get("target") for pid, m in managed.items()},
               "exit_retries": {pid: m.get("retries") for pid, m in managed.items() if m.get("retries")},
               "unresolved_exits": unresolved}
    return {"health": health, "health_reasons": ([snap["halted"]] if snap["halted"] else []) + problems +
            ["position %s has no working protective exit" % p for p in unprotected] + [a["reason"] for a in alerts] +
            ["position %s has an unresolved exit (retry budget exhausted)" % p for p in unresolved] +
            ["session %s held back after repeated failures" % d for d in held],
            "engine": {"last_successful_session": last_session, "service": e.state.runs[-1] if e.state.runs else None,
                       "last_recovery": e.state.recoveries[-1] if e.state.recoveries else None},
            "strategy_monitoring": strategies, "trading": trading, "shadow": shadow_summary(e.home),
            "data": data_status(data_root, e),
            "last_processed_session": last_session,
            "last_session_summary": e.state.sessions.get(last_session) if last_session else None,
            "data_freshness": {"last_event": last_event, "engine_clock": e.clock.now().isoformat()},
            "positions": snap["positions"], "managed_positions": managed,
            "pending_orders": snap["open_orders"],
            "active_protective_exits": {pid: m["working_exits"] for pid, m in managed.items()},
            "pnl": {"realized": snap["realized"], "unrealized": snap["unrealized"], "costs": snap["costs"], "cash": snap["cash"],
                    "equity": snap["equity"], "by_day": snap["pnl_by_day"], "closed_by_strategy": snap["closed_by_strategy"]},
            "risk_utilization": X.utilization(e), "kill_switch": snap["kill_switch"], "disabled_strategies": snap["disabled"],
            "reconciliation": {"clean": not problems, "problems": problems},
            "last_successful_recovery": ok_rec[-1]["at"] if ok_rec else None, "ledger_events": snap["ledger_events"],
            "strategies": snap["strategies"]}
