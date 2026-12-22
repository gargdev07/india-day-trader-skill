"""Operational coverage of the already frozen PBO shortlist, never approval evidence."""
import datetime as dt
import json
from pathlib import Path

from .. import calendar as cal
from ..engine import warmup
from ..research.momentum_comparison import KEYS
from ..research import prospective_shadow as PS
from ..strategy import registry
from .alerts import last_nightly_session


def session_coverage(start, now, observed, reference_through):
    """Count expected completed sessions only; do not infer sessions in unknown calendars."""
    expected, unknown = [], []
    day = start
    while day<=now.date():
        scheduled=cal.primary_session(day)
        if scheduled is None:
            unknown.append(str(day))
        elif scheduled:
            session=cal.session(day)
            if day<now.date() or (session and session.close and now>=cal.cash_final_close(session)):
                expected.append(str(day))
        day+=dt.timedelta(days=1)
    complete=set(observed)&set(expected)
    missing=set(expected)-complete
    stale=[d for d in expected if reference_through is None or d>str(reference_through)]
    return {'expected_sessions':expected,'observed_sessions':sorted(complete),'missing_sessions':sorted(missing),
            'missing_reference_sessions':stale,'unexpected_markers':sorted(set(observed)-set(expected)),
            'unverified_calendar_dates':unknown,'reference_through':str(reference_through) if reference_through else None,
            'coverage_pct':round(100*len(complete)/len(expected),2) if expected else None}


def _monthly(day):
    """First scheduled cash session, never just the first available file."""
    cursor = day.replace(day=1)
    while cursor <= day:
        scheduled = cal.primary_session(cursor)
        if scheduled is None:
            return None
        if scheduled:
            return cursor == day
        cursor += dt.timedelta(days=1)
    return False


def monthly_progress(reports, cutoff, coverage):
    """Operational history estimates only. Keep the frozen signal decisions intact."""
    latest = {}
    try:
        source = json.loads((reports/'latest.json').read_bytes())
        date = dt.date.fromisoformat(source['session'])
        fresh = source['freshness']
        count = fresh['forward_sessions']
        if (date <= cutoff and type(count) is int and count>0
                and fresh.get('fresh') is True and fresh.get('index_current') is True
                and fresh.get('cash') == fresh.get('index_last') == str(date)
                and str(date) <= (coverage['reference_through'] or '')
                and json.loads((reports/f'{date}.json').read_bytes()) == source):
            latest = source
    except (OSError,KeyError,ValueError,TypeError,AttributeError):
        pass
    held = latest['freshness']['forward_sessions'] if latest else None
    next_date = None
    for offset in range(1,40):
        day = cutoff+dt.timedelta(days=offset)
        scheduled = _monthly(day)
        if scheduled is None:
            break
        if scheduled:
            next_date = str(day)
            break
    due = [d for d in coverage['expected_sessions'] if _monthly(dt.date.fromisoformat(d))]
    rows = []
    for key in KEYS:
        # gap_in_lookback checks i-n, inclusive of the current bar.
        minimum = warmup.required_bars(registry.REGISTRY[key]())+1
        remaining = max(0,minimum-held) if held is not None else None
        status = 'No rebalance due yet'
        if due:
            day = due[-1]
            status = 'Missing monthly session'
            if day in coverage['observed_sessions']:
                status = 'Unverified monthly report'
                try:
                    report = json.loads((reports/f'{day}.json').read_bytes())
                    row = report['strategies'][key.split('@')[0]]
                    fresh = report['freshness']
                    if row.get('error'):
                        status = 'Evaluation error'
                    elif (report['session'] == day and fresh.get('fresh') is True
                          and fresh.get('index_current') is True and fresh.get('cash') == fresh.get('index_last') == day
                          and day not in coverage['missing_reference_sessions']):
                        status = 'Evaluated' if row['evaluated']>0 else 'No eligible universe'
                except (OSError,ValueError,KeyError,TypeError,AttributeError):
                    pass
        rows.append(dict(strategy=key,minimum=minimum,remaining=remaining,status=status))
    return dict(report_date=latest.get('session'),forward_sessions=held,rows=rows,
                last_due=due[-1] if due else None,next_scheduled=next_date,
                missing_rebalances=[d for d in due if d in coverage['missing_sessions']])


def inspect(h, now):
    """Use the existing immutable plan and verified ledger; never change either."""
    # For today before the close, exclude today from the underlying diagnostic.
    cutoff=now.date()
    session=cal.session(cutoff) if cal.primary_session(cutoff) is not None else None
    if session is not None and (session.close is None or now<cal.cash_final_close(session)):
        cutoff-=dt.timedelta(days=1)
    result=PS.audit(PS.PLAN, h['daily']/'shadow'/'shadow_ledger.sqlite', cutoff)
    start=dt.date.fromisoformat(result['first_eligible_date'])
    result['coverage']=session_coverage(start,now,result['sessions'],last_nightly_session(h['data']))
    result['monthly_progress']=monthly_progress(h['daily']/'shadow'/'reports',cutoff,result['coverage'])
    through=result['coverage']['reference_through']
    if through and through<=str(cutoff):
        try:
            from ..research.momentum_history import forward
            result['forward_history']=forward(h['data'],dt.date.fromisoformat(through))
        except (ImportError,OSError,ValueError,TypeError,RuntimeError,KeyError):
            result['forward_history']={'error':'Forward cash or index coverage could not be verified.'}
    result['scope_note']='A session marker is not independent timestamp, trade or portfolio evidence.'
    return result
