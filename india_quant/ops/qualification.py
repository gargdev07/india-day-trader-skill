"""Offline collection and qualification monitor; cannot approve a strategy or submit an order."""
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

from .. import calendar as cal
from ..data.atomic import publish_text
from ..data.store import RawStore
from ..live.runtime import RunLock, LockHeld
from .alerts import last_nightly_session
from .reference_repair import source_status

START, END = dt.date(2026, 12, 22), dt.date(2027, 6, 30)
LOCK = 'research/intraday_qualification_execution_window_lock_2026-12-21.json'
SCRIPT = 'research/intraday_qualification_execution_window.py'
SYMBOLS = ('RELIANCE', 'HDFCBANK', 'ICICIBANK', 'INFY', 'TCS', 'SBIN', 'AXISBANK', 'LT')
CANDIDATES = {'cost_aware_retest', 'vwap_trend_pullback', 'failed_breakdown'}


def validate_evidence(report, as_of, lock_bytes):
    """Reconcile a dated frozen report before it can appear as historical evidence."""
    end = min(END, as_of - dt.timedelta(days=1))
    count = len(cal.trading_days(START, end))
    complete = end == END
    digests = {hashlib.sha256(lock_bytes).hexdigest()}
    # Only the zero-session preflight predates Git's LF normalization.
    if as_of == dt.date(2026,12,21):
        original = lock_bytes.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
        digests.add(hashlib.sha256(original).hexdigest())
    if report.get('lock_sha256') not in digests:
        raise ValueError('Prospective report lock mismatch')
    expected = dict(mode='prospective', start=str(START), end=str(end) if end >= START else None,
                    execution_slots=72, expected_sessions=count)
    if any(report.get(k) != v for k, v in expected.items()) or report.get('window_complete') is not complete:
        raise ValueError('Prospective report does not match frozen window or lock')
    if any(report.get(k) is not False for k in ('approved','forward_paper_verified','independent_review_verified')):
        raise ValueError('Historical report cannot authorize paper or live execution')
    coverage = report['coverage']
    if set(coverage) != (set(SYMBOLS) if count else set()) or set(report['candidates']) != CANDIDATES:
        raise ValueError('Incorrect qualification universe or candidate set')
    for row in coverage.values():
        if (row['expected'] != count or type(row['usable']) is not int or not 0 <= row['usable'] <= count
                or row['unavailable'] != count - row['usable']):
            raise ValueError('Invalid session counts')
    if type(report['regime_dates']) is not int or not 0 <= report['regime_dates'] <= count:
        raise ValueError('Invalid index coverage')
    covered = count > 0 and report['regime_dates'] == count and all(r['usable']==count for r in coverage.values())
    for row in report['candidates'].values():
        passed = True
        for scenario in ('base','stress'):
            r = row[scenario]
            regimes, ci, avg = r['regime_trades'], r['day_cluster_90pct'], r['avg_net_r']
            n, dates = r['trades'], r['trade_dates']
            if (any(type(v) is not int or v < 0 for v in (n, dates, r['unresolved'], *regimes.values()))
                    or dates > min(count,n) or bool(n) != bool(dates)
                    or set(regimes) != {'up','down','flat'} or sum(regimes.values()) > n
                    or (covered and sum(regimes.values()) != n)
                    or (avg is None) != (n == 0) or (avg is not None and not math.isfinite(avg))
                    or (ci is None) != (dates < 20)
                    or (ci is not None and (len(ci)!=2 or not all(map(math.isfinite,ci)) or ci[0]>ci[1]))):
                raise ValueError('Inconsistent qualification metrics')
            checks = dict(fixed_window_complete=complete, coverage_complete=covered,
                          minimum_200_trades=n>=200, minimum_20_trade_dates=dates>=20,
                          two_regimes=min(regimes['up'],regimes['down'])>=20,
                          positive_net_mean=avg is not None and avg>0,
                          positive_day_cluster_lower=ci is not None and ci[0]>0,
                          zero_unresolved=r['unresolved']==0)
            recorded = r['checks']
            if (set(recorded) != set(checks)|{'not_single_month','not_single_symbol'}
                    or any(type(v) is not bool for v in recorded.values())
                    or any(recorded[k] is not v for k,v in checks.items())
                    or r['historical_pass'] is not all(recorded.values())):
                raise ValueError('Inconsistent qualification checks')
            passed = passed and r['historical_pass']
        status = ('HISTORICAL GATE PASSED; PAPER AND REVIEW REQUIRED' if passed else
                  'INSUFFICIENT / FAILED QUALIFICATION' if count else 'AWAITING PROSPECTIVE DATA')
        if row['approved'] is not False or row['historical_pass'] is not passed or row['status'] != status:
            raise ValueError('Inconsistent candidate decision')
    return covered


def required_symbols(day):
    return SYMBOLS if START <= day <= END else ()


def latest_candle(path):
    """Metadata only: freshness, not proof of complete candle coverage."""
    if not path.is_file():
        return None
    import pyarrow.parquet as pq
    metadata = pq.ParquetFile(path).metadata
    maxima = []
    for n in range(metadata.num_row_groups):
        group = metadata.row_group(n)
        col = next((group.column(i) for i in range(group.num_columns)
                    if group.column(i).path_in_schema == 't'), None)
        if col is None or col.statistics is None or not col.statistics.has_min_max:
            return None
        maxima.append(col.statistics.max.astimezone(cal.ist()).date())
    return max(maxima, default=None)


def slot_gaps(timestamps, sessions):
    """Compare timestamps to the frozen 09:15–15:10, 72-slot execution window."""
    slots = {day: set() for day in sessions}
    duplicates = set()
    for value in timestamps:
        t = cal.to_ist(value)
        minute = t.hour * 60 + t.minute - 555
        if t.date() not in slots or not 0 <= minute <= 355 or minute % 5 or t.second or t.microsecond:
            continue
        day_slots = slots[t.date()]
        if minute in day_slots:
            duplicates.add(t.date())
        day_slots.add(minute)
    return {str(day): {'missing_slots': 72 - len(values), 'duplicate_slots': day in duplicates}
            for day, values in slots.items() if len(values) != 72 or day in duplicates}


def candle_gaps(path, sessions):
    if not sessions:
        return {}
    if not path.is_file():
        return slot_gaps([], sessions)
    import pyarrow.parquet as pq
    lo = dt.datetime.combine(min(sessions), dt.time(), cal.ist())
    hi = dt.datetime.combine(max(sessions) + dt.timedelta(days=1), dt.time(), cal.ist())
    values = pq.read_table(path, columns=['t'], filters=[('t', '>=', lo), ('t', '<', hi)])['t'].to_pylist()
    return slot_gaps(values, sessions)


def collection_status(history, day):
    """A fetch report is operational telemetry, never independently verified candle proof."""
    if day is None:return {'state':'NO COMPLETED SESSION','planned_instruments':9}
    path=Path(history)/'quality'/f'qualification-{day}.json'
    try:
        report=json.loads(path.read_text(encoding='utf-8'))
        if report.get('kind')!='qualification-nightly' or report.get('day')!=str(day):
            raise ValueError('unexpected capture report identity')
        issues = [report.get(key, {}) for key in ('slot_gaps', 'fetch_errors', 'skipped')]
        pending = report.get('quality_pending_dates', [])
        if (any(not isinstance(group, dict) for group in issues)
                or not isinstance(pending, list) or any(not isinstance(d, str) for d in pending)
                or type(report.get('collection_complete')) is not bool):
            raise ValueError('Malformed capture report')
        planned = report.get('planned_symbols')
        if planned is not None and (not isinstance(planned, list)
                or sorted(planned) != sorted((*SYMBOLS, 'Nifty 50'))):
            raise ValueError('Unexpected capture universe')
        complete = report['collection_complete'] and not any(issues)
        totals = report.get('totals', {})
        counts = {key: totals.get(key, 0) for key in ('quarantined', 'no_bhavcopy', 'truncated')}
        if any(type(value) is not int or value < 0 for value in counts.values()):
            raise ValueError('Invalid candle quality counts')
        return {'state':'REPORTED COMPLETE' if complete else 'INCOMPLETE / NOT VERIFIED',
                'quality_counts':counts, 'local_recheck':report.get('local_recheck') is True,
                'session':str(day),'planned_instruments':9,'quality_pending_dates':report.get('quality_pending_dates',[]),
                'slot_gap_instruments':sorted(report.get('slot_gaps',{})), 'fetch_error_instruments':sorted(report.get('fetch_errors',{})),
                'skipped_instruments':sorted(report.get('skipped',{})), 'quality_error':report.get('quality_error'),
                'qualification_evidence':False}
    except FileNotFoundError:
        return {'state':'NO TARGETED CAPTURE REPORT','session':str(day),'planned_instruments':9,'qualification_evidence':False}
    except (OSError,ValueError,TypeError,AttributeError):
        return {'state':'CAPTURE REPORT INVALID','session':str(day),'planned_instruments':9,'qualification_evidence':False}


def refresh(repo, h, as_of, *, run=subprocess.run):
    """Serialize scheduled and manual audits; a competing call must not replace status."""
    lock = RunLock(h['ops'] / 'qualification.lock')
    try:
        lock.acquire()
    except LockHeld:
        return {'as_of': str(as_of), 'state': 'AUDIT ALREADY RUNNING', 'approved': False}
    try:
        return _refresh(repo, h, as_of, run=run)
    finally:
        lock.release()


def _refresh(repo, h, as_of, *, run):
    """Publish a mutable operational status, not an immutable evidence report until data is available."""
    repo = Path(repo)
    now=dt.datetime.now(cal.ist())
    status = {'as_of': str(as_of), 'checked_at': now.isoformat(),
              'state': 'AWAITING PROSPECTIVE DATA', 'approved': False,
              'window_start': str(START), 'window_end': str(END), 'missing': [], 'latest_candles': {}, 'candle_gaps': {}}
    def save():
        p = h['ops'] / 'qualification_status.json'
        p.parent.mkdir(parents=True, exist_ok=True)
        publish_text(p, json.dumps(status, indent=2) + '\n')
        return status

    try:
        if as_of > now.date():
            raise ValueError('Future as-of date prohibited')
        lock_bytes = (repo / LOCK).read_bytes()
        lock = json.loads(lock_bytes)
        if (lock['prospective_from'], lock['prospective_to']) != (str(START), str(END)):
            raise ValueError('Frozen window mismatch')
        if not lock['files'] or any(hashlib.sha256((repo / name).read_bytes()).hexdigest() != digest
                                     for name, digest in lock['files'].items()):
            raise ValueError('Frozen input hash mismatch')
        status['lock_verified'] = True
        daily = last_nightly_session(h['data'])
        status['daily_through'] = str(daily) if daily else None
        # Warn in advance when a future calendar year is not yet verified, without blocking today's known sessions.
        status['unverified_calendar_years'] = []
        status['unverified_fo_calendar_years'] = []
        for year in range(START.year, END.year + 1):
            if cal.primary_session(dt.date(year, 1, 1)) is None:
                status['unverified_calendar_years'].append(year)
            config=cal._cal()['years'].get(str(year),{})
            if config.get('verified')!='primary' or 'fo' not in config.get('verified_segments', ['cash','fo']):
                status['unverified_fo_calendar_years'].append(year)
        # The frozen runner uses dates strictly prior to as_of. Operational coverage can
        # additionally expose today's completed session without advancing that evidence cutoff.
        latest_reference = as_of - dt.timedelta(days=1)
        if as_of == now.date() and cal.primary_session(as_of):
            today=cal.session(as_of)
            if today.close and now>=cal.cash_final_close(today):
                latest_reference=as_of
        while cal.primary_session(latest_reference) is False:
            latest_reference -= dt.timedelta(days=1)
        if cal.primary_session(latest_reference) is None:
            raise cal.CalendarError(f'No verified primary NSE calendar for {latest_reference.year}')
        status['latest_completed_reference_session'] = str(latest_reference)
        status['reference_stale'] = daily is None or daily < latest_reference
        status['reference_gaps'] = {}
        if daily and daily < latest_reference:
            # Bounded, read-only repair plan: record exact recent missing CM/FO sources; never download from here.
            raw = RawStore(h['data'])
            cursor = max(daily + dt.timedelta(days=1), latest_reference - dt.timedelta(days=30))
            status['reference_gap_plan_truncated'] = cursor > daily + dt.timedelta(days=1)
            while cursor <= latest_reference:
                if cal.primary_session(cursor):
                    key = str(cursor)
                    status['reference_gaps'][key] = {
                        segment: source_status(raw, segment, cursor)
                        for segment in ('cm', 'fo')}
                cursor += dt.timedelta(days=1)
        end = min(END, as_of - dt.timedelta(days=1))
        sessions = list(cal.trading_days(START, end)) if end >= START else []
        operational_end=min(END,latest_reference)
        completed=list(cal.trading_days(START,operational_end)) if operational_end>=START else []
        status['completed_sessions']=len(completed)
        status['latest_completed_qualification_session']=str(completed[-1]) if completed else None
        status['raw_collection']=collection_status(h['history'],completed[-1] if completed else None)
        status['same_day_pending_audit']=len(completed)>len(sessions)
        status['expected_sessions'] = len(sessions)
        status['latest_expected_session'] = str(sessions[-1]) if sessions else None
        if not sessions:
            if completed and status['reference_stale']:
                status['state']='WAITING FOR DATA'
                status['missing'].append('NSE daily reference')
            return save()
        for sym in (*SYMBOLS, 'NIFTY_50'):
            latest = latest_candle(h['history'] / '5min' / (sym + '.parquet'))
            status['latest_candles'][sym] = str(latest) if latest else None
            # A stale file may also have interior holes. Inspect the full window,
            # even when parquet metadata is unavailable.
            gaps = candle_gaps(h['history'] / '5min' / (sym + '.parquet'), sessions)
            if gaps:
                status['candle_gaps'][sym] = gaps
                status['missing'].append(sym)
        status['confirmed_missing_slots']=sum(g['missing_slots'] for days in status['candle_gaps'].values() for g in days.values())
        if daily is None or daily < sessions[-1]:
            status['missing'].append('NSE daily reference')
        if status['missing']:
            status['state'] = 'WAITING FOR DATA'
            return save()
        # The frozen runner reads these exact local roots; never silently audit a different dataset.
        if (h['data'].resolve() != (repo.parent / 'qdata').resolve() or
                h['history'].resolve() != (repo.parent / 'market_history' / 'kotak').resolve()):
            raise ValueError('Frozen runner requires its registered data roots')
        report = repo / 'research' / 'reports' / f'intraday_qualification_execution_window_prospective_{as_of}.json'
        if not report.exists():
            status['state'] = 'RUNNING OFFLINE AUDIT'
            save()
            result = run([sys.executable, '-I', '-S', str(repo / SCRIPT), 'prospective', '--as-of', str(as_of)],
                         cwd=repo, timeout=1800, check=False)
            if result.returncode:
                raise RuntimeError(f'Frozen audit exit code {result.returncode}')
        evidence = json.loads(report.read_text(encoding='utf-8'))
        covered = validate_evidence(evidence, as_of, lock_bytes)
        status.update(state='REPORT AVAILABLE' if covered else 'INCOMPLETE COVERAGE', report=report.name,
                      candidates={key: value['status'] for key, value in evidence['candidates'].items()})
    except cal.CalendarError as exc:
        status.update(state='WAITING FOR VERIFIED CALENDAR', error=str(exc))
    except Exception as exc:
        status.update(state='AUDIT ERROR', error=f'{type(exc).__name__}: {exc}')
    return save()
