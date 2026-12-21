"""Read-only release evidence for a monthly cash strategy."""

import argparse
import datetime as dt
import json
import math
import re
import sqlite3
from pathlib import Path

from .. import calendar as cal, safety
from ..data.pipeline import _published_cash_date
from ..data.store import StoreError
from ..paper.broker import State, WORKING
from ..paper.ledger import Ledger, LedgerDamaged
from ..research import experiments, runner
from ..research.target_reference import SectorHistory
from ..research.target_replay import cash_rows
from ..strategy import registry, sim
from .target_book import OPEN, OPEN_DONE, TARGET
from .target_shadow import SETUP, SOURCE, WINDOW, cash_archive_digest, journal_digest, missing_accounted_sessions, next_decision_date

MIN_OBSERVED_SESSIONS = 20


def latest_completed_cash_session(now):
    local = cal.to_ist(now)
    day = local.date()
    for _ in range(15):
        try:
            if cal.primary_session(day) is None:
                return None
            session = cal.session(day)
        except cal.CalendarError:
            return None
        if session and session.close and cal.cash_final_close(session) <= local:
            return day
        day -= dt.timedelta(days=1)
    return None


def check_holdout(strategy, records, protocol_sha):
    key, fingerprint = strategy.definition.key(), strategy.definition.fingerprint()
    opens = [e for e in records if e["kind"] == "holdout_opened" and e.get("strategy") == key]
    results = [e for e in records if e["kind"] == "holdout" and e.get("strategy") == key]
    if len(opens) != 1 or len(results) != 1:
        return None
    opened, result = opens[0], results[0]
    validation = next((e for e in records if e["id"] == opened.get("validation_id")), {})
    if not (validation.get("kind") in ("validation", "revision_validation")
            and validation.get("strategy") == key and validation.get("verdict") == "PASS"
            and validation["id"] < opened["id"] < result["id"] and result.get("verdict") == "PASS"):
        return None
    # A historical passing validation cannot override a later failed
    # revision. At opening, the linked validation must have been the
    # latest exact-version validation; subsequent evidence may revoke it.
    validations = [e for e in records if e.get("strategy") == key and
                   e.get("kind") in ("validation", "revision_validation")]
    prior = [e for e in validations if e["id"] < opened["id"]]
    if not prior or prior[-1]["id"] != validation["id"]:
        return None
    latest = validations[-1]
    if latest.get("verdict") != "PASS":
        return None
    newer_development = [e for e in records if e.get("strategy") == key and
                         e.get("kind") in ("development", "revision_development") and
                         e["id"] > validation["id"]]
    if newer_development and newer_development[-1].get("verdict") != "PASS":
        return None
    for event in (validation, opened, result, latest):
        if (event.get("fingerprint"), event.get("protocol_sha256"), event.get("engine_version")) != (
                fingerprint, protocol_sha, sim.ENGINE_VERSION):
            return None
    return result["id"]


def verify_source_files(day, files, normalized_root, raw_root, *, opening_count=None):
    """Verify the bytes against the original ledger commitment, not just hash syntax."""
    names={f['file'] for f in files}
    if len(names)!=len(files) or any(not re.fullmatch(r'frames-[A-Za-z0-9-]+\.jsonl',name) for name in names):
        raise ValueError('invalid recorder file names')
    norm=Path(normalized_root)/day;raw=Path(raw_root)/day
    if names!={p.name for p in norm.glob('frames-*.jsonl')} or names!={p.name for p in raw.glob('frames-*.jsonl')}:
        raise ValueError('recorded raw or normalized session files missing or changed')
    expected_meta={Path(name).with_suffix('.meta.json').name for name in names}
    for entry in files:
        name=entry['file']
        if not re.fullmatch(r'[0-9a-f]{64}',entry.get('raw_sha256','')):
            raise ValueError(f'no raw digest for {name}')
        if journal_digest(norm/name)!=entry['sha256'] or journal_digest(raw/name)!=entry['raw_sha256']:
            raise ValueError(f'journal digest mismatch: {name}')
        if not re.fullmatch(r'[0-9a-f]{64}',entry.get('meta_sha256','')):
            raise ValueError(f'no recorder metadata digest for {name}')
        if journal_digest((raw/name).with_suffix('.meta.json'))!=entry['meta_sha256']:
            raise ValueError(f'recorder metadata digest mismatch: {name}')
    if expected_meta!={p.name for p in raw.glob('frames-*.meta.json')}:
        raise ValueError('recorder metadata file set changed')
    if opening_count is not None:
        from ..intraday.quote_provenance import verify_opening_quotes
        if type(opening_count) is not int or opening_count<=0 or verify_opening_quotes(
                dt.date.fromisoformat(day),[norm/name for name in names],raw_root)!=opening_count:
            raise ValueError('raw opening quote proof is incomplete or changed')


def verify_capture_sectors(payload, captured, history):
    """Release requires current, reproducible sector labels for all selected securities."""
    labels,source=history.as_of(captured)
    if source is None or source!=payload.get('sector_source'):
        raise ValueError('no matching point-in-time sector snapshot')
    expected_key='ind_nifty500list_'+captured.date().isoformat()+'.csv'
    if source['key']!=expected_key or cal.to_ist(dt.datetime.fromisoformat(source['retrieved_at'])).date()!=captured.date():
        raise ValueError('sector snapshot is not from the capture session')
    targets=payload.get('targets');sectors=payload.get('sectors')
    if not isinstance(targets,list) or not isinstance(sectors,dict):raise ValueError('missing target sectors')
    names={row['symbol'] for row in targets}
    if set(sectors)!=names:raise ValueError('sector labels do not match target symbols')
    missing=sorted(s for s in names if not labels.get(s) or str(labels[s]).strip().upper()=='UNKNOWN' or sectors[s]!=labels[s])
    if missing:raise ValueError('unverified sector labels: '+', '.join(missing))


def verify_cash_sources(root, day, sources):
    """The prior and current session archives must match the recorded commitments."""
    prior = day - dt.timedelta(days=1)
    while cal.primary_session(prior) is False:
        prior -= dt.timedelta(days=1)
    if cal.primary_session(prior) is not True:
        raise ValueError('previous cash session is unverified')
    if not isinstance(sources, dict) or set(sources) != {str(prior), str(day)}:
        raise ValueError('missing prior/current cash archive proof')
    for d, digest in sources.items():
        if not isinstance(digest, str) or not re.fullmatch(r'[0-9a-f]{64}', digest) or cash_archive_digest(root, d) != digest:
            raise ValueError('cash archive digest mismatch: ' + d)
    rows = cash_rows(Path(root), day)
    if not rows or cash_archive_digest(root, day) != sources[str(day)]:
        raise ValueError('closing cash archive is unreadable or changed during audit')
    return rows


def verify_closing_valuation(state, payload, rows):
    """Audit cash, held quantities, official closing marks and the resulting NAV."""
    def number(value):
        return type(value) in (int, float) and math.isfinite(value)
    def equal(value, expected):
        return number(value) and number(expected) and math.isclose(value, expected, rel_tol=0, abs_tol=1e-6)
    if not number(state.capital) or state.capital <= 0 or not number(state.cash) or state.cash < -1e-6:
        raise ValueError('invalid account capital or cash')
    if any(o['status'] in WORKING for o in state.orders.values()):
        raise ValueError('working orders remain at close')
    positions = state.open_positions()
    marks = payload.get('marks')
    if (not isinstance(marks, dict) or set(marks) != set(positions) or type(payload.get('positions')) is not int
            or payload['positions'] != len(positions)):
        raise ValueError('closing marks do not cover exact held inventory')
    nav = state.cash
    for symbol, pos in positions.items():
        qty = pos['qty']
        close = rows.get(symbol, {}).get('close')
        if (pos['instrument'].kind != 'cash' or pos['product'] != 'CNC' or type(qty) is not int or qty <= 0
                or not number(close) or close <= 0 or not equal(marks[symbol], close)):
            raise ValueError('invalid held quantity or official close: ' + symbol)
        nav += qty * close
    if (not equal(payload.get('equity'), nav) or not equal(payload.get('cash'), round(state.cash, 2))
            or not equal(payload.get('total_costs'), round(state.total_costs, 2))
            or not equal(payload.get('realized_net_today'), round(state.day_net.get(payload['date'], 0.), 2))):
        raise ValueError('closing account values do not reconcile')
    return nav


def shadow_evidence(path, strategy, *, journal_roots=None, source_cache=None, reference_root=None):
    if not path.is_file():
        return None
    ledger = Ledger(path, read_only=True)
    try:
        events = list(ledger.events())
    finally:
        ledger.close()
    key, fingerprint = strategy.definition.key(), strategy.definition.fingerprint()
    if not any(e["kind"] == SETUP and e["payload"].get("strategy") == key for e in events):
        raise ValueError("not a shadow ledger for this strategy")
    state = State()
    targets, sources, started, completed, marks = {}, set(), set(), set(), {}
    incomplete_quotes = set()
    manually_paused = set()
    journal_issues={}
    sector_issues={}
    valuation_issues, cash_sources = {}, {}
    history=SectorHistory(reference_root) if reference_root is not None else None
    execution_windows, expected_orders, incomplete_execution = set(), {}, set()
    fill_days = set()
    buy_days = set()
    for event in events:
        p = event["payload"]
        kind = event["kind"]
        if kind == TARGET:
            if p.get("key") != key or p.get("fingerprint") != fingerprint:
                raise ValueError("shadow ledger used a different strategy definition")
            day = dt.date.fromisoformat(p["date"])
            captured = cal.to_ist(dt.datetime.fromisoformat(event["at"]))
            session = cal.session(day)
            if (cal.primary_session(day) is not True or not session or session.close is None or captured.date() != day or captured < cal.cash_final_close(session)
                    or p["date"] in targets):
                raise ValueError("invalid prospective target capture")
            targets[p["date"]] = captured
            if history is not None:
                try:verify_capture_sectors(p,captured,history)
                except (OSError,ValueError,TypeError,KeyError,StoreError) as exc:sector_issues[p['date']]=str(exc)
        elif kind == SOURCE:
            when = cal.to_ist(dt.datetime.fromisoformat(event["at"]))
            captured = targets.get(p["target"])
            day = dt.date.fromisoformat(p["date"])
            session = cal.session(day)
            latest = max((d for d in targets if d < p["date"]), default=None)
            if (captured is None or p["target"] != latest or cal.primary_session(day) is not True or not session or session.open is None or session.close is None
                    or captured >= session.open or when != session.open + dt.timedelta(minutes=1)):
                raise ValueError("quote evidence has no prior capture and source files")
            files = p.get("files")
            if (not files or any(not isinstance(f, dict) or not f.get("file")
                                 or not re.fullmatch(r"[0-9a-f]{64}", f.get("sha256", "")) for f in files)
                    or p["date"] in sources):
                raise ValueError("quote evidence has invalid or duplicate sources")
            sources.add(p["date"])
            if (p.get("manual_entry_control") or {}).get("paused") is True:
                manually_paused.add(p["date"])
            cash_sources[p["date"]] = p.get("cash_sources")
            if journal_roots is not None:
                # Cache only within this caller's audit, never persist a prior pass.
                cache_key=(tuple(map(str,journal_roots)),p['date'],json.dumps(files,sort_keys=True),p.get('raw_opening_quotes'))
                if source_cache is not None and cache_key in source_cache:
                    issue=source_cache[cache_key]
                else:
                    issue=None
                    try:
                        if type(p.get('raw_opening_quotes')) is not int or p['raw_opening_quotes']<=0:
                            raise ValueError('no raw opening quote proof')
                        verify_source_files(p['date'],files,*journal_roots,opening_count=p['raw_opening_quotes'])
                    except (OSError,ValueError,TypeError) as exc:
                        issue=str(exc)
                    if source_cache is not None:source_cache[cache_key]=issue
                if issue:journal_issues[p['date']]=issue
            if "required_opening_quotes" not in p or p.get("missing_opening_quotes") != []:
                incomplete_quotes.add(p["date"])
        elif kind == OPEN:
            if p.get("strategy") != key or p["date"] not in sources or p["date"] in started:
                raise ValueError("opening batch has no matching quote evidence")
            started.add(p["date"])
        elif kind == OPEN_DONE:
            if p.get("strategy") != key or p["date"] not in started or p["date"] in completed:
                raise ValueError("opening completion has no matching batch")
            completed.add(p["date"])
            expected_orders[p["date"]] = {oid for oid, order in state.orders.items() if order["status"] in WORKING}
        elif kind == WINDOW:
            day = p['date']
            session = cal.session(dt.date.fromisoformat(day))
            when = cal.to_ist(dt.datetime.fromisoformat(event['at']))
            required, missing = p.get('required_orders'), p.get('missing_orders')
            if (day not in completed or day in execution_windows or not session or session.open is None
                    or when != session.open + dt.timedelta(minutes=2)
                    or not isinstance(required, list) or not isinstance(missing, list)
                    or any(not isinstance(x, str) for x in required+missing)
                    or len(set(required)) != len(required) or len(set(missing)) != len(missing)
                    or set(required) != expected_orders[day] or not set(missing) <= set(required)):
                raise ValueError('invalid execution-window evidence')
            execution_windows.add(day)
            if missing:
                incomplete_execution.add(day)
        elif kind == "eod_snapshot":
            day = dt.date.fromisoformat(p["date"])
            session = cal.session(day)
            marked = cal.to_ist(dt.datetime.fromisoformat(event["at"]))
            if (not session or session.close is None or marked.date() != day or marked < cal.cash_final_close(session)
                    or p["date"] in marks):
                raise ValueError("invalid closing valuation")
            if reference_root is not None:
                try:
                    rows = verify_cash_sources(reference_root, day, cash_sources.get(p['date']))
                    verify_closing_valuation(state, p, rows)
                except (OSError, ValueError, TypeError, KeyError, OverflowError) as exc:
                    valuation_issues[p['date']] = str(exc)
            equity = p.get("equity")
            marks[p["date"]] = equity if type(equity) in (int, float) and math.isfinite(equity) else None
        elif kind == "engine_portfolio_news" and "monthly_manual_entry_pause" in (p.get("reasons") or []):
            manually_paused.add(event["at"][:10])
        elif kind == "fill":
            fill_days.add(event["at"][:10])
            if p.get('modelled_spread') is not False:
                incomplete_execution.add(event['at'][:10])
            if state.orders[p["client_order_id"]]["side"] == "BUY":
                buy_days.add(event["at"][:10])
        state.apply(event)
    accounted = sources & started & completed & marks.keys()
    incomplete_execution |= sources - execution_windows
    observed = {d for d in accounted - incomplete_quotes - incomplete_execution - manually_paused - journal_issues.keys() - valuation_issues.keys() if marks.get(d) is not None}
    missing = []
    if targets:
        through = dt.date.fromisoformat(max(set(targets) | sources | marks.keys()))
        missing = missing_accounted_sessions(min(targets), through, accounted)
    return {"captures": sorted(targets), "observed_sessions": sorted(observed),
            "accounted_sessions": sorted(accounted), "missing_sessions": missing,
            "filled_sessions": sorted(observed & fill_days), "entry_fill_sessions": sorted(observed & buy_days),
            "unreconciled_sessions": sorted((started - completed) | (completed - started) |
                                           (sources - (started & completed & marks.keys()))),
            "unpriced_sessions": sorted(sources - observed - manually_paused),
            "manually_paused_sessions": sorted(manually_paused),
            "incomplete_quote_sessions": sorted(incomplete_quotes),
            "incomplete_execution_sessions": sorted(incomplete_execution),
            "journal_integrity_issues": journal_issues,
            "sector_integrity_issues": sector_issues,
            "valuation_integrity_issues": valuation_issues,
            "kill_reason": state.kill_reason, "suspension": state.suspended.get(strategy.definition.id),
            "working_orders": sum(order["status"] in WORKING for order in state.orders.values())}


def assess(root, strategy, now, *, runtime_homes=None):
    root = Path(root)
    key = strategy.definition.key()
    checks = {}

    def put(check, passed, detail):
        checks[check] = {"passed": bool(passed), "detail": detail}

    put("live_lock", safety.LIVE_TRADING_ENABLED, "Live execution is disabled in this build.")
    put("broker_route", False, "The Kotak adapter only generates dry-run requests. No verified live order route exists.")
    status = registry.status_for(strategy.definition)
    put("strategy_review", status == "PAPER_ACTIVE", status or "No strategy status recorded.")
    _, protocol_sha = runner.load_protocol()
    errors = experiments.verify()
    holdout_id = check_holdout(strategy, experiments.read(), protocol_sha) if not errors else None
    put("research_holdout", holdout_id is not None,
        holdout_id or "No current-engine passing holdout linked to a passing validation for this version.")
    put("overnight_protection", False, "No verified durable broker-side overnight protection; CNC routing remains prohibited.")
    put("funds_reconciliation", False, "No independently reconciled real-account funding snapshot or cash-only buying power proof.")
    put("holdings_reconciliation", False, "No fresh independent real-account holdings reconciliation linked to this release.")
    put("portfolio_edge", False, "No approved held-out portfolio result for this execution path and its benchmark.")
    cash = max((p.stem for p in (root / "validated" / "cm").glob("????-??-??.parquet")), default=None)
    expected = latest_completed_cash_session(now)
    put("cash_data", expected is not None and cash == str(expected), {"validated_through": cash,
                                                                    "required_through": expected})
    try:
        adjusted = _published_cash_date(root)
    except (OSError, ValueError, KeyError) as exc:
        put("adjusted_cash_data", False, {"error": str(exc), "required_through": expected})
    else:
        put("adjusted_cash_data", expected is not None and adjusted == str(expected),
            {"adjusted_through": adjusted, "required_through": expected})
    upcoming = next_decision_date(cal.to_ist(now).date())
    put("next_month_calendar", upcoming is not None, upcoming or "Next monthly session is unverified.")
    try:
        from ..ops import homes
        h=runtime_homes or homes()
        shadow = shadow_evidence(root / "live" / "target_shadow" / key / "shadow.sqlite", strategy,
                                 journal_roots=(h['intraday']/'normalized',h['feed']),reference_root=root)
    except (LedgerDamaged, ValueError, TypeError, KeyError, OverflowError, sqlite3.Error, StoreError, OSError) as e:
        shadow = None
        put("shadow_integrity", False, str(e))
    if "shadow_integrity" not in checks:
        put("shadow_integrity", shadow is not None, "Verified hash chain." if shadow else "No shadow ledger.")
    sessions = len(shadow["observed_sessions"]) if shadow else 0
    fills = len(shadow["entry_fill_sessions"]) if shadow else 0
    put("shadow_observations", sessions >= MIN_OBSERVED_SESSIONS and fills > 0,
        {"observed_sessions": sessions, "with_entry_fills": fills, "minimum_sessions": MIN_OBSERVED_SESSIONS})
    if not shadow:
        put('closing_valuation',False,'No audited prospective closing valuation.')
        put('sector_provenance',False,'No audited prospective capture.')
        put('quote_provenance',False,'No independently reconstructed prospective quote observation.')
    if shadow:
        put('closing_valuation',bool(shadow['observed_sessions']) and not shadow['valuation_integrity_issues'],
            {'issues':shadow['valuation_integrity_issues'],'observed_sessions':sessions})
        put('sector_provenance',bool(shadow['captures']) and not shadow['sector_integrity_issues'],
            {'captures':shadow['captures'],'issues':shadow['sector_integrity_issues']})
        put('quote_provenance',bool(shadow['observed_sessions']) and not shadow['journal_integrity_issues'],
            {'journal_integrity_issues':shadow['journal_integrity_issues'],'observed_sessions':sessions})
        put("shadow_current", expected is not None and str(expected) in shadow["observed_sessions"],
            "The latest completed session needs a reconciled observation.")
        put("shadow_reconciled", not (shadow["unreconciled_sessions"] or shadow["unpriced_sessions"] or shadow["missing_sessions"] or
                                     shadow["working_orders"] or shadow["kill_reason"] or shadow["suspension"]), shadow)
    from . import target_control
    manual=target_control.status(root)
    put("monthly_manual_entry_pause", not manual["paused"], manual)
    return {"strategy": key, "ready": all(check["passed"] for check in checks.values()), "checks": checks}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("strategy")
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args(argv)
    report = assess(args.root, registry.get(args.strategy), dt.datetime.now(cal.ist()))
    print(json.dumps(report, indent=2, default=str))
    return 0 if report["ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

