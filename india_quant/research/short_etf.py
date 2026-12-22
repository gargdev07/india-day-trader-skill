"""Dated short-window ETF experiment. No broker access, approval or orders."""
import datetime as dt
import hashlib
import json
import math
from pathlib import Path

from .. import calendar as cal
from ..engine.warmup import HoldoutGuard
from ..ops.alerts import last_nightly_session
from . import etf_risk_balance as etf

PLAN = Path(__file__).resolve().parents[2]/'research/PREREG_SHORT_ETF_2026-12-23.md'
REPORT = 'short_etf_20261223.json'


def coverage(first,last,rows):
    days = set()
    day = first
    while day <= last:
        if cal.primary_session(day) is None:
            raise ValueError('Unconfirmed calendar')
        if cal.primary_session(day):
            days.add(day)
        day += dt.timedelta(days=1)
    if last not in days:
        raise ValueError('Invalid last session')
    seen = set()
    for row in rows:
        key = row['date'],row['symbol']
        if (key in seen or key[0] not in days or key[1] not in etf.SYMBOLS
                or row['suspect_jump'] is not False or row['adj_factor']!=1
                or row['close'] is None or not math.isfinite(row['close']) or row['close']<=0):
            raise ValueError('Invalid ETF observation')
        seen.add(key)
    streak=0
    for d in sorted(days,reverse=True):
        if not all((d,s) in seen for s in etf.SYMBOLS):
            break
        streak+=1
    return dict(through=str(last), aligned_closes=streak, required=etf.SHORT_CLOSES,
                enough_history=streak>=etf.SHORT_CLOSES)


def forward(data):
    import pyarrow.parquet as pq
    guard=HoldoutGuard()
    first=guard.p['forward_from']
    last=last_nightly_session(data)
    if not last or last<first or last>=dt.datetime.now(cal.ist()).date():
        raise ValueError('Expected a completed prior session')
    t=pq.read_table(data/'processed/cash_eq_adjusted.parquet',
                    columns=['date','symbol','close','adj_factor','suspect_jump'],
                    filters=[('date','>=',first),('date','<=',last),('symbol','in',list(etf.SYMBOLS))])
    guard.check_dates(set(t['date'].to_pylist()),'short ETF coverage')
    return coverage(first,last,t.to_pylist())


def run(base):
    from ..data.atomic import publish_text
    data=base/'qdata'
    source=data/'processed/cash_eq_adjusted.parquet'
    digest=hashlib.sha256(source.read_bytes()).hexdigest()
    report=etf.evaluate(etf.load_bars(data),candidate=etf.SHORT_MODE)
    if digest!=hashlib.sha256(source.read_bytes()).hexdigest():
        raise ValueError('Market file changed during test')
    report.update(plan_sha256=hashlib.sha256(PLAN.read_bytes()).hexdigest(),
                  data_sha256=digest,window=[str(etf.START),str(etf.END)],
                  candidate=etf.SHORT_MODE,promotion_allowed=False)
    try:
        report['forward']=forward(data)
    except (OSError,ValueError) as exc:
        report['forward']={'error':str(exc)}
    publish_text(base/'ops'/REPORT,json.dumps(report,allow_nan=False,indent=2))
    return report


def dashboard(report,reference):
    """Recheck published numbers. Never grant permissions based on a cached flag."""
    if (report['candidate']!=etf.SHORT_MODE or report['promotion_allowed'] is not False
            or report['evidence']!='exploratory_development_only'
            or report['window']!=[str(etf.START),str(etf.END)]
            or report['plan_sha256']!=hashlib.sha256(PLAN.read_bytes()).hexdigest()):
        raise ValueError('Different experiment')
    def metrics(pair,key):
        result=pair[key]
        m=result['metrics']
        if (not all(math.isfinite(m[k]) for k in ('final','total_return_pct','max_drawdown_pct','sharpe'))
                or result['audit']['final']!=m['final'] or not 0<=m['max_drawdown_pct']<=100
                or not math.isclose(m['final']/1000-100,m['total_return_pct'],abs_tol=.00501)
                or not math.isfinite(result['fees']) or result['fees']<0):
            raise ValueError('Inconsistent ETF account')
        return m
    rows=[]
    for label in ('base','stress'):
        scenario=report['scenarios'][label]
        full=scenario['full']
        a,b=(metrics(full,k) for k in (etf.SHORT_MODE,'equal'))
        if any(m['start']!='2020-06-30' or m['end']!=str(etf.END) for m in (a,b)):
            raise ValueError('Wrong development dates')
        folds=scenario['folds']
        if set(folds)!={str(y) for y in range(2021,2026)}:
            raise ValueError('Wrong folds')
        wins=sum(metrics(pair,etf.SHORT_MODE)['total_return_pct']>metrics(pair,'equal')['total_return_pct']
                 for pair in folds.values())
        checks={'return':a['total_return_pct']>b['total_return_pct'],'sharpe':a['sharpe']>b['sharpe'],
                'drawdown':a['max_drawdown_pct']<=b['max_drawdown_pct'],'folds':wins>=4}
        if (scenario['screen_checks']!=checks or scenario['fold_wins']!=wins
                or scenario['screen_pass'] is not all(checks.values())):
            raise ValueError('ETF screen mismatch')
        rows.append(dict(label=label,account=a['total_return_pct'],control=b['total_return_pct'],
                         excess=round(a['total_return_pct']-b['total_return_pct'],2),
                         drawdown=a['max_drawdown_pct'],control_drawdown=b['max_drawdown_pct'],
                         sharpe=a['sharpe'],control_sharpe=b['sharpe'],wins=wins,
                         failed=[k for k,v in checks.items() if not v]))
    if report['exploratory_pass'] is not all(not row['failed'] for row in rows):
        raise ValueError('Unexpected combined verdict')
    f=report.get('forward') or {}
    return dict(rows=rows,through=f.get('through'),required=etf.SHORT_CLOSES,aligned=f.get('aligned_closes'),
                stale=not reference or f.get('through')!=str(reference),promotion_allowed=False)
