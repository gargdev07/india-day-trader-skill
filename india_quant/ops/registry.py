"""The central strategy execution registry: EVERY strategy version, where it is evaluated, and what it did in a session.

One entry per registered version (india_quant.strategy.registry) plus the intraday runtime's own candidates
(config/intraday/intraday.json). Each has exactly one evaluation venue, chosen by what its rules need:

  daily_shadow      per-stock and cross-sectional daily strategies: the daily engine's shadow evaluator, after the
                    session's NSE end-of-day data is published (engine/shadow.py; hypothetical positions, own ledger)
  forward_tracker   index futures and index options strategies: the nightly forward run (live/forward.py) on NSE's F&O
                    bhavcopy, with the futures / option-chain simulators. Never on underlying-only data.
  intraday_shadow   intraday strategies: the intraday shadow book on live Kotak 5-minute candles (intraday/shadow_book.py)

collect(day) reads only persisted records (ledgers, reports, telemetry) and returns one audit record per strategy:
evaluated or not, how many evaluation cycles, signals, hypothetical entries / exits, gate rejections, net P&L, and an
explicit reason whenever something did not happen. Nothing is skipped silently: a strategy with no record at all is
reported as NOT EVALUATED with the reason. write_audit() stores the records under <ops home>/audit/<date>.json.
"""

import datetime as _dt
import json
import sqlite3
from pathlib import Path

from ..strategy import registry as SR
from . import homes

VENUE = {"per_stock": "daily_shadow", "cross_sectional": "daily_shadow", "futures": "forward_tracker",
         "options": "forward_tracker", "intraday": "intraday_shadow"}
FO_POLICY = ("RESEARCH ONLY (F&O policy, fix plan B21; docs/FUTURES.md, docs/OPTIONS.md): no F&O structure is traded "
             "until capital >= 3 x Kotak's real margin for it (B15), its version passes the v22 gates and holdout, and "
             "Kotak's backtesting tool agrees within 10 % of premium (B16). None holds today.")
RETIRED = "retired"
RESEARCH_ONLY = "research_only"          # fix plan B9: momentum v2 trades forward only once a family passes
MONTHLY_SHADOW = "monthly_shadow"
NOT_LIVE = (RETIRED, RESEARCH_ONLY)
CADENCE = {MONTHLY_SHADOW: "monthly targets at first verified cash close; prospective observations on later sessions","daily_shadow": "once per session, after NSE end-of-day data is published (about 21:30 IST)",
           "forward_tracker": "once per session, in the 21:30 IST daily run",
           "intraday_shadow": "every completed 5-minute candle, 09:15-15:10 IST",
           RETIRED: "not evaluated: retired from the books (fix plan B12)",
           RESEARCH_ONLY: "not evaluated live: the research runner only, until a family passes (fix plan B9)"}
INTRADAY_CANDIDATES = ("intraday_orb", "intraday_orb_volume", "intraday_vwap_reclaim")
DATA = {MONTHLY_SHADOW: "validated NSE cash archives and recorded opening Kotak quotes","daily_shadow": "NSE cash end-of-day (qdata/processed/cash_eq_adjusted.parquet), NSE index closes",
        "forward_tracker": "NSE F&O end-of-day (qdata/processed/futidx.parquet, optidx.parquet)",
        "intraday_shadow": "live Kotak Neo ticks -> 5-minute candles (market_feed/kotak)",
        RETIRED: "none: not evaluated",
        RESEARCH_ONLY: "qdata, through the research runner (development, validation, holdout)"}


def _warmup(impl):
    try:
        from ..engine import warmup as W
        return W.required_bars(impl)
    except Exception:
        return None


def shadow_key(d):
    """The key the daily shadow ledger uses for this version (engine/shadow.py candidates())."""
    return d.id if d.version == "1" else d.key()


def catalog():
    """-> [entry] for every strategy version and runtime candidate, in a stable order."""
    from ..intraday.shadow_book import retired as _retired
    gone = _retired()
    out = []
    for key in SR.keys():
        impl = SR.REGISTRY[key]()
        d = impl.definition
        venue = RETIRED if d.id in gone else (RESEARCH_ONLY if getattr(impl, "HOLD_WHILE_SELECTED", False)
                                              else VENUE[d.kind])
        try:
            status = SR.status_for(d) or "UNREVIEWED_VERSION"
        except Exception:
            status = None
        if venue == RESEARCH_ONLY and status in ("PAPER_APPROVED", "PAPER_ACTIVE"):
            from ..live.target_daily import CANDIDATES
            if d.id in CANDIDATES:
                venue = MONTHLY_SHADOW
        out.append({"key": key, "id": d.id, "version": d.version, "name": d.name, "kind": d.kind,
                    "timeframe": "5m" if d.kind == "intraday" else "daily", "universe": d.universe,
                    "required_data": list(d.required_data), "data_source": DATA[venue],
                    "warmup_bars": _warmup(impl) if d.kind != "intraday" else int(d.p.get("first_bar", d.p.get("or_bars", 3))),
                    "params": d.p, "entry": d.entry, "exit": d.exit, "stop": d.stop, "direction": d.direction,
                    "registry_status": status, "venue": venue, "cadence": CADENCE[venue],
                    "ledger_key": shadow_key(d) if venue == "daily_shadow" else (d.id if venue == "intraday_shadow" else key),
                    "retired": gone.get(d.id),
                    "gate": "isolated monthly paper book only; no verified live route" if venue == MONTHLY_SHADOW else FO_POLICY if venue == "forward_tracker" else
                            ("shadow only: activation gate refuses every paper order (status %s)" % status
                             if status not in ("PAPER_APPROVED", "PAPER_ACTIVE") else "approved for paper")})
    try:
        from ..intraday.runtime import load_intraday_config
        for s in load_intraday_config()["strategies"]:
            if s["id"] in INTRADAY_CANDIDATES:
                venue = RETIRED if s["id"] in gone else "intraday_shadow"
                out.append({"key": "%s@runtime" % s["id"], "id": s["id"], "version": "runtime", "name": s["id"],
                            "kind": "intraday", "timeframe": s["timeframe"], "universe": "the session's subscribed NSE equities",
                            "required_data": ["5-minute OHLCV"], "data_source": DATA["intraday_shadow"],
                            "warmup_bars": int((s.get("params") or {}).get("range_minutes", 15)) // 5,
                            "params": s.get("params") or {}, "entry": s.get("note", ""), "exit": "target / stop / 15:10 square-off",
                            "stop": "the rule's stop (range low or session low)", "direction": "long",
                            "registry_status": "UNREGISTERED_CANDIDATE", "venue": venue,
                            "cadence": CADENCE[venue], "ledger_key": s["id"], "retired": gone.get(s["id"]),
                            "gate": "shadow only: not a registered strategy; the main book's gate refuses every order"})
    except Exception:
        pass
    # Preserve immutable registry status; separately mark older versions for presentation.
    latest = {}
    for e in out:
        if str(e['version']).isdigit():
            if e['id'] not in latest or int(e['version']) > int(latest[e['id']]['version']):
                latest[e['id']] = e
    for e in out:
        new = latest.get(e['id'])
        older = new is not None and str(e['version']).isdigit() and int(e['version']) < int(new['version'])
        e['superseded_by'] = new['key'] if older else None
        e['display_status'] = 'SUPERSEDED_VERSION' if older and e['registry_status'] == 'UNREVIEWED_VERSION' else e['registry_status']
    return out


# ---------------------------------------------------------------- persisted records

NOISY = ("engine_market_event", "engine_market_event_done", "engine_event_stage")   # one per tick/candle: never listed


def _first_5m_candle(path, day):
    """'HH:MM' of the session's first 5-minute candle event in an intraday ledger, or None."""
    path = Path(path)
    if not path.exists():
        return None
    con = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, timeout=10)
    try:
        r = con.execute("select payload from events where kind='engine_market_event' and at like ? and payload like ? "
                        "order by seq limit 1", ("%s%%" % day, '%"C|5m|%')).fetchone()
        return json.loads(r[0])["event_id"].rsplit("|", 1)[-1][11:16] if r else None
    except (sqlite3.Error, ValueError, KeyError):
        return None
    finally:
        con.close()


def _events(path, day=None, kinds=None, exclude=None):
    """Ledger events (read only). -> [(at, kind, payload)]; [] when the ledger does not exist."""
    path = Path(path)
    if not path.exists():
        return []
    con = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, timeout=10)
    try:
        q, args = "select at, kind, payload from events", []
        cond = []
        if day:
            cond.append("at like ?")
            args.append("%s%%" % day)
        if kinds:
            cond.append("kind in (%s)" % ",".join("?" * len(kinds)))
            args += list(kinds)
        if exclude:
            cond.append("kind not in (%s)" % ",".join("?" * len(exclude)))
            args += list(exclude)
        if cond:
            q += " where " + " and ".join(cond)
        return [(a, k, json.loads(p)) for a, k, p in con.execute(q + " order by seq", args)]
    except sqlite3.Error:
        return []
    finally:
        con.close()


def _json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _blank(entry, day):
    return {"key": entry["key"], "id": entry["id"], "version": entry["version"], "kind": entry["kind"],
            "timeframe": entry["timeframe"], "venue": entry["venue"], "registry_status": entry["registry_status"],
            "display_status": entry.get("display_status", entry["registry_status"]), "superseded_by": entry.get("superseded_by"),
            "session": str(day), "evaluated": False, "data_available": False, "evaluation_cycles": 0, "signals": 0,
            "entries": 0, "exits": 0, "gate_rejections": 0, "rejections": {}, "net_pnl": None, "costs": None,
            "open_positions": None, "reason": None, "errors": [], "warnings": []}


def _daily_shadow(entries, day, h):
    out = {}
    ledger = h["daily"] / "shadow" / "shadow_ledger.sqlite"
    report = _json(h["daily"] / "shadow" / "reports" / ("%s.json" % day))
    evs = _events(ledger, None, ("shadow_signal", "shadow_entry", "shadow_exit", "shadow_rejected", "shadow_session_done",
                                 "shadow_entry_dropped"))
    done = any(k == "shadow_session_done" and p.get("date") == str(day) for _, k, p in evs)
    status = _json(h["daily"] / "engine_status.json") or {}
    for e in entries:
        r = _blank(e, day)
        lk = e["ledger_key"]
        mine = [(k, p) for _, k, p in evs if p.get("strategy") == lk]
        r["signals"] = sum(1 for k, p in mine if k == "shadow_signal" and p.get("session") == str(day))
        r["entries"] = sum(1 for k, p in mine if k == "shadow_entry" and p.get("date") == str(day))
        ex = [p for k, p in mine if k == "shadow_exit" and p.get("date") == str(day)]
        r["exits"] = len(ex)
        r["net_pnl"] = round(sum(p.get("net") or 0 for p in ex), 2) if ex else (0.0 if done else None)
        r["costs"] = round(sum(p.get("costs") or 0 for p in ex) +
                           sum(p.get("costs") or 0 for k, p in mine if k == "shadow_entry" and p.get("date") == str(day)), 2)
        rej = {}
        for k, p in mine:
            if k == "shadow_rejected" and p.get("session") == str(day):
                rej[p["reason_class"]] = rej.get(p["reason_class"], 0) + p.get("count", 0)
        r["rejections"] = rej
        r["gate_rejections"] = r["signals"]            # every shadow signal is refused by the activation gate for paper
        sr = ((report or {}).get("strategies") or {}).get(lk)
        if done and sr is not None:
            r["evaluated"], r["data_available"] = True, True
            r["evaluation_cycles"] = sr.get("evaluated", 0)
            if sr.get("error"):
                r["errors"].append(sr["error"])
            r["reason"] = sr.get("note") or ("no signal: no instrument met the entry rule" if not r["signals"] else None)
        elif done:
            r["data_available"] = True
            r["reason"] = ("NOT EVALUATED: the daily engine that processed %s was running code that did not load this "
                           "version (restart the daily engine to load it)" % day)
        else:
            r["reason"] = ("NOT EVALUATED YET: the daily engine evaluates a session after its NSE end-of-day data is "
                           "published (about 21:30 IST); engine state: %s, last heartbeat %s"
                           % (status.get("state", "unknown"), status.get("heartbeat_at", "never")))
        out[e["key"]] = r
    return out


def _forward(entries, day, h):
    out = {}
    doc = _json(h["data"] / "live" / "reports" / ("%s.json" % day))
    latest = _json(h["data"] / "live" / "reports" / "latest_status.json") or {}
    fwd = (doc or {}).get("forward") or {}
    for e in entries:
        r = _blank(e, day)
        f = fwd.get(e["key"])
        if f is None:
            r["reason"] = ("NOT EVALUATED YET: the nightly run has no report for %s (last run %s, watermark %s)"
                           % (day, latest.get("run_id", "none"), (latest.get("dates") or {}).get("nse_watermark")))
            if doc is not None:
                r["reason"] = "NOT EVALUATED: not in the forward tracker's list (config/live/forward.json) when %s ran" % day
        elif f.get("error") or f.get("skipped"):
            r["errors"].append(f.get("error") or f.get("skipped"))
            r["reason"] = "NOT EVALUATED: %s" % (f.get("error") or f.get("skipped"))
        else:
            r["data_available"] = f.get("last_session") == str(day)
            r["evaluated"] = r["data_available"]
            r["evaluation_cycles"] = 1 if r["evaluated"] else 0
            tr = f.get("trades") or []
            r["signals"] = sum(1 for t in tr if t.get("signal_date") == str(day)) + len(f.get("next_session_signals") or [])
            r["entries"] = sum(1 for t in tr if t.get("entry_date") == str(day))
            ex = [t for t in tr if t.get("exit_date") == str(day)]
            r["exits"] = len(ex)
            r["net_pnl"] = round(sum(t.get("net") or 0 for t in ex), 2)
            r["costs"] = round(sum(t.get("costs") or 0 for t in ex), 2)
            r["forward_to_date"] = f.get("summary")
            r["gate_rejections"] = r["signals"]
            big = [t for t in tr if e["kind"] == "futures" and (t.get("entry") or 0) * (t.get("shares") or 0) > 100000]
            if big:                                    # 1 lot of NIFTY is about Rs 16 lakh: read the R multiples
                r["warnings"].append("Rs figures are for 1 lot (notional up to Rs %s), far above the Rs 1,00,000 paper "
                                     "capital, which could not carry the margin: read the R multiples, not the rupees"
                                     % format(int(max(t["entry"] * t["shares"] for t in big)), ","))
            elif e["kind"] == "options" and tr:
                r["warnings"].append("Rs figures are for 1 lot at end-of-day option prices (fills not audited, costs not "
                                     "reconciled): read the R multiples")
            if not r["evaluated"]:
                r["reason"] = "NOT EVALUATED: the %s data ends %s" % (e["kind"], f.get("last_session"))
            elif not (r["signals"] or r["entries"] or r["exits"]):
                r["reason"] = "no signal: the rule's entry condition was not met on %s" % day
        out[e["key"]] = r
    return out


def evaluation_frequency(home, day, timeframe="5m"):
    """Per intraday strategy, from the book's own evaluation records and candle store:
    {strategy: {version, instruments, candles_produced, evaluated, signals, no_signal, skipped, skip_reasons,
                missed: [(instrument, HH:MM)] (a produced candle with no record at all),
                feed_gaps: {instrument: [HH:MM]} (a 5-minute slot of the session with no candle)}}.
    A candle is "produced" when the candle engine stored it; "missed" means the strategy was never handed it."""
    home = Path(home)
    slots = ["%02d:%02d" % divmod(555 + 5 * k, 60) for k in range(75)]          # 09:15 .. 15:25
    produced = {}
    p = home / "candles" / ("%s.jsonl" % day)
    if p.exists():
        with open(p, encoding="utf-8") as fh:
            for ln in fh:
                try:
                    c = json.loads(ln)
                except ValueError:
                    continue
                if c.get("timeframe") == timeframe:
                    produced.setdefault(c["instrument"], set()).add(c["start"][11:16])
    recs = {}
    p = home / "evaluations" / ("%s.jsonl" % day)
    available = p.exists()
    if available:
        with open(p, encoding="utf-8") as fh:
            for ln in fh:
                try:
                    r = json.loads(ln)
                except ValueError:
                    continue
                if r.get("timeframe") == timeframe:
                    recs.setdefault(r["strategy"], {})[(r["instrument"], r["candle"][11:16])] = r
    out = {"__available__": available, "__produced__": {k: len(v) for k, v in produced.items()}}
    for sid, by in recs.items():
        insts = sorted({k[0] for k in by})
        skip = {}
        for r in by.values():
            if r["result"] == "skipped":
                skip[r["reason"]] = skip.get(r["reason"], 0) + 1
        missed = sorted((i, t) for i in insts for t in produced.get(i, ()) if (i, t) not in by)
        out[sid] = {"version": next(iter(by.values()))["version"], "instruments": insts,
                    "candles_produced": sum(len(produced.get(i, ())) for i in insts),
                    "expected_full_session": 75 * len(insts), "records": len(by),
                    "evaluated": sum(1 for r in by.values() if r["result"] != "skipped"),
                    "signals": sum(1 for r in by.values() if r["result"] == "signal"),
                    "no_signal": sum(1 for r in by.values() if r["result"] == "no_signal"),
                    "skipped": sum(1 for r in by.values() if r["result"] == "skipped"), "skip_reasons": skip,
                    "missed": missed[:200], "missed_count": len(missed),
                    "feed_gaps": {i: [t for t in slots if t not in produced.get(i, ())] for i in insts},
                    "feed_gap_count": sum(1 for i in insts for t in slots if t not in produced.get(i, ()))}
    return out


def _intraday(entries, day, h):
    out = {}
    home = h["intraday_shadow"]
    tel = _json(home / "telemetry.json") or {}
    same_day = str(tel.get("at", ""))[:10] == str(day)
    st = tel.get("strategy") or {}
    loaded, by = st.get("loaded") or {}, st.get("evaluations_by") or {}
    evs = _events(home / "ledger.sqlite", str(day), ("engine_signal", "engine_signal_suppressed", "engine_order_created",
                                                     "engine_order_state", "engine_risk_decision", "engine_started",
                                                     "fill", "order_filled", "position_closed", "engine_position_closed"))
    all_kinds = _events(home / "ledger.sqlite", str(day), exclude=NOISY)
    started = any(k == "engine_started" for _, k, _p in evs)
    first_candle = _first_5m_candle(home / "ledger.sqlite", day)
    orders = {p["order_id"]: p for _, k, p in evs if k == "engine_order_created"}
    fills, closed, pos_strategy = {}, {}, {}
    accepted = {}                                      # orders the engine did not create (the 15:15 square-off)
    for _, k, p in all_kinds:                          # a fill names its order; a closed position names its entry order
        if k == "order_accepted" and p.get("client_order_id") not in orders:
            accepted[p.get("client_order_id")] = {"strategy": p.get("strategy"), "role": "square-off"}
        elif k == "fill":
            o = orders.get(p.get("client_order_id")) or accepted.get(p.get("client_order_id"))
            if o:
                fills.setdefault(o.get("strategy"), []).append(dict(p, role=o.get("role")))
        elif k == "engine_exit_policy":
            pos_strategy[p.get("position_id")] = (orders.get(p.get("entry_order")) or {}).get("strategy")
        elif k == "engine_exit_closed":
            closed.setdefault(pos_strategy.get(p.get("position_id")), []).append(p)
    freq = evaluation_frequency(home, day)
    for e in entries:
        r = _blank(e, day)
        sid = e["id"]
        r["frequency"] = freq.get(sid)
        sig = [p for _, k, p in evs if k == "engine_signal" and p.get("strategy") == sid]
        sup = [p for _, k, p in evs if k == "engine_signal_suppressed" and p.get("strategy") == sid]
        rej = [p for _, k, p in evs if k == "engine_risk_decision" and p.get("strategy") == sid and not p.get("approved")]
        r["signals"] = len(sig)
        r["gate_rejections"] = len(rej)
        for p in rej:
            key = "%s: %s" % (p.get("layer"), "; ".join(p.get("reasons") or [])[:120])
            r["rejections"][key] = r["rejections"].get(key, 0) + 1
        if sup:
            r["rejections"]["suppressed before a signal (data quality / no fresh quote)"] = len(sup)
        r["entries"] = len({p.get("client_order_id") for p in fills.get(sid, []) if p.get("role") == "entry"})
        r["costs"] = round(sum(p.get("costs") or 0 for p in fills.get(sid, [])), 2) if started else None
        r["exits"] = len(closed.get(sid, []))
        fs = fills.get(sid, [])                        # realized cash flow of closed round trips, net of costs
        bought = sum(p["qty"] for p in fs if p.get("side") == "BUY")
        sold = sum(p["qty"] for p in fs if p.get("side") == "SELL")
        if fs and bought == sold:
            r["net_pnl"] = round(sum((p["price"] * p["qty"]) * (1 if p["side"] == "SELL" else -1) for p in fs)
                                 - sum(p.get("costs") or 0 for p in fs), 2)
        elif fs:
            r["net_pnl"] = None
            r["warnings"].append("a position is still open: realized P&L is not final")
        else:
            r["net_pnl"] = 0.0 if started else None
        r["orders"] = sum(1 for o in orders.values() if o.get("strategy") == sid)
        if not started:
            r["reason"] = ("NOT EVALUATED: the intraday shadow book did not run on %s (no engine_started event in %s)"
                           % (day, home / "ledger.sqlite"))
        elif same_day and sid not in loaded:
            why = (st.get("excluded") or {}).get(sid, "not loaded by the shadow book")
            r["reason"] = "NOT EVALUATED: %s" % why
            r["errors"].append(why)
        else:
            r["evaluated"], r["data_available"] = True, True
            f = r["frequency"]
            r["evaluation_cycles"] = f["records"] if f else (by.get(sid) if same_day and sid in by else None)
            if f and f["missed_count"]:
                r["errors"].append("MISSED EVALUATIONS: %d produced candle(s) were never handed to this strategy, e.g. %s"
                                   % (f["missed_count"], f["missed"][:3]))
            if f and f["feed_gap_count"]:
                r["warnings"].append("%d of %d five-minute slots have no candle (feed gaps or a late start)"
                                     % (f["feed_gap_count"], f["expected_full_session"]))
            if not f and not freq.get("__available__"):
                r["warnings"].append("no per-candle evaluation record for this session (recorded from 17 Nov 2026)")
            elif not f:
                r["warnings"].append("no candle of an eligible instrument reached this strategy")
            if first_candle and first_candle != "09:15":
                r["warnings"].append("the first 5-minute candle of the session is %s, not 09:15: rules that need the "
                                     "opening range or the session VWAP from the open could not signal" % first_candle)
            if not r["signals"]:
                r["reason"] = ("no signal: " + (r["warnings"][0] if r["warnings"] else
                                                "no instrument met the entry rule on a completed 5-minute candle"))
        out[e["key"]] = r
    return out


def _monthly_shadow(entry, day, h):
    """Report actual persisted monthly activity, not a claim of qualifying release evidence."""
    from ..paper.ledger import Ledger
    from ..live.target_book import TARGET, OPEN_DONE
    from ..live.target_shadow import SOURCE, WINDOW
    record = _blank(entry, day)
    path = h['data']/'live'/'target_shadow'/entry['key']/'shadow.sqlite'
    if not path.is_file():
        record['reason'] = 'NOT EVALUATED: no monthly paper ledger'
        return record
    try:
        ledger = Ledger(path, read_only=True)
        try:
            own = [e for e in ledger.events() if e['payload'].get('date') == str(day)]
        finally:
            ledger.close()
        kinds = {e['kind'] for e in own}
        captured = TARGET in kinds
        observed = {SOURCE, OPEN_DONE, WINDOW, 'eod_snapshot'} <= kinds
        record['evaluated'] = captured or observed
        record['data_available'] = record['evaluated']
        record['evaluation_cycles'] = int(captured)+int(observed)
        if captured:
            record['signals'] = sum(len(e['payload'].get('targets', [])) for e in own if e['kind']==TARGET)
        record['reason'] = ('Monthly capture / observation recorded; see Release readiness for qualification.' if record['evaluated']
                            else 'NOT EVALUATED: waiting for verified monthly capture or complete observation')
    except Exception as exc:
        record['reason'] = 'NOT EVALUATED: monthly paper ledger unavailable or damaged'
        record['errors'].append(type(exc).__name__)
    return record


def collect(day=None, h=None):
    """-> {"session", "generated_at", "strategies": [audit record per catalog entry], "totals"} from persisted records."""
    from .. import calendar as cal
    h = h or homes()
    day = day or _dt.datetime.now(cal.ist()).date()
    cat = catalog()
    recs = {}
    recs.update(_daily_shadow([e for e in cat if e["venue"] == "daily_shadow"], day, h))
    recs.update(_forward([e for e in cat if e["venue"] == "forward_tracker"], day, h))
    recs.update(_intraday([e for e in cat if e["venue"] == "intraday_shadow"], day, h))
    for e in cat:
        if e["venue"] == MONTHLY_SHADOW:
            recs[e["key"]] = _monthly_shadow(e, day, h)
        if e["venue"] == RESEARCH_ONLY:
            recs[e["key"]] = dict(_blank(e, day), reason="NOT EVALUATED, research only: momentum v2 trades forward only "
                                                         "after a family passes (research/PREREGISTRATION_MOMENTUM_V2.md)")
        if e["venue"] == RETIRED:
            recs[e["key"]] = dict(_blank(e, day), reason="NOT EVALUATED, retired: %s" % e.get("retired"))
    rows = [recs[e["key"]] for e in cat]
    missing = [e["key"] for e in cat if e["key"] not in recs]
    assert not missing, missing                                   # every catalog entry has a record: nothing is skipped
    tot = {"strategies": len(rows), "evaluated": sum(1 for r in rows if r["evaluated"]),
           "not_evaluated": sum(1 for r in rows if not r["evaluated"] and r["venue"] not in NOT_LIVE),
           "retired": sum(1 for r in rows if r["venue"] == RETIRED),
           "research_only": sum(1 for r in rows if r["venue"] == RESEARCH_ONLY),
           "signals": sum(r["signals"] for r in rows), "entries": sum(r["entries"] for r in rows),
           "exits": sum(r["exits"] for r in rows),
           "net_pnl": round(sum(r["net_pnl"] or 0 for r in rows), 2),
           "by_venue": {v: {"strategies": sum(1 for r in rows if r["venue"] == v),
                            "evaluated": sum(1 for r in rows if r["venue"] == v and r["evaluated"])}
                        for v in ("daily_shadow", "forward_tracker", "intraday_shadow", MONTHLY_SHADOW)}}
    return {"session": str(day), "is_session": cal.session(day) is not None,
            "generated_at": _dt.datetime.now(cal.ist()).isoformat(), "strategies": rows, "totals": tot}


def write_audit(doc, h=None):
    from ..data.atomic import publish_text
    h = h or homes()
    d = h["ops"] / "audit"
    d.mkdir(parents=True, exist_ok=True)
    p = d / ("%s.json" % doc["session"])
    publish_text(p, json.dumps(doc, indent=1, default=str))
    with open(d / "audit.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"at": doc["generated_at"], "session": doc["session"], "totals": doc["totals"],
                             "not_evaluated": {r["key"]: r["reason"] for r in doc["strategies"] if not r["evaluated"] and r["venue"] not in NOT_LIVE}},
                            default=str) + "\n")
    return p
