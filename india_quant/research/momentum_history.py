"""Check fixed signal calculations on archived cohorts. No orders, fitting or qualification."""
from bisect import bisect_right
from collections import defaultdict
from datetime import date, timedelta
from functools import lru_cache
import hashlib
import math

from ..engine import warmup
from .. import calendar as cal
from ..strategy import registry
from . import experiments, runner
from .momentum_comparison import KEYS, load_signals


def first_monthly_check(through, remaining):
    """Best case assuming no gaps. Never forecast through unverified calendars."""
    if remaining < 0:
        raise ValueError('Invalid shortfall')
    last_month=(through.year,through.month)
    for offset in range(1,730):
        day=through+timedelta(days=offset)
        scheduled=cal.primary_session(day)
        if scheduled is None:
            return None
        if not scheduled:
            continue
        remaining-=1
        month=(day.year,day.month)
        if month!=last_month and remaining<=0:
            return str(day)
        last_month=month
    return None


def assess_forward(first,through,cash,index,need,locked):
    """History only. Individual forward EQ bars and benchmark dates must be real."""
    expected=set()
    for offset in range((through-first).days+1):
        d=first+timedelta(days=offset)
        scheduled=cal.primary_session(d)
        if scheduled is None:
            raise ValueError('Calendar unavailable')
        if scheduled:
            expected.add(d)
    if not expected or through not in expected:
        raise ValueError('Missing completed session')
    by_stock=defaultdict(set)
    for symbol,day in cash:
        if day not in expected or day in by_stock[symbol]:
            raise ValueError('Duplicate or off-calendar equity row')
        by_stock[symbol].add(day)
    idx=set(index)
    if len(idx)!=len(index) or idx-expected:
        raise ValueError('Duplicate or off-calendar Nifty row')
    available=[len(days) for days in by_stock.values() if through in days]
    best=max(available,default=0)
    short=max(0,need-best,warmup.MARKET_FILTER_BARS-len(idx))
    return dict(through=str(through),sessions=len(expected),index_bars=len(idx),
                index_missing=sorted(map(str,expected-idx)),active_equities=len(available),
                longest=best,complete_equities=available.count(len(expected)),
                minimum=need,remaining=short,earliest=first_monthly_check(through,short),
                meets_stock_window=sum(n>=need for n in available),locked_target=locked,
                promotion_allowed=False)


def forward(data,through):
    paths=[data/'processed'/n for n in ('cash_eq_adjusted.parquet','index_eod.parquet')]
    stamp=tuple((p.stat().st_size,p.stat().st_mtime_ns) for p in paths)
    return _forward(*paths,through,stamp)


@lru_cache(maxsize=2)
def _forward(cash_file,index_file,through,stamp):
    import pyarrow.parquet as pq
    guard=warmup.HoldoutGuard()
    first=guard.p['forward_from']
    if through<first:
        raise ValueError('No forward data')
    filters=[('date','>=',first),('date','<=',through)]
    cash=pq.read_table(cash_file,columns=['symbol','date','close'],filters=filters)
    index=pq.read_table(index_file,columns=['date','close'],filters=filters+[('symbol','=','NIFTY')])
    def prices(table):
        guard.check_dates(set(table['date'].to_pylist()),'forward history')
        for row in table.to_pylist():
            if row['close'] is not None and math.isfinite(row['close']) and row['close']>0:
                yield row
    strategies=[registry.REGISTRY[key]() for key in KEYS]
    need=max(minimum_history(s) for s in strategies)
    locked=max(warmup.required_bars(s)+1 for s in strategies)
    result=assess_forward(first,through,((r['symbol'],r['date']) for r in prices(cash)),
                          [r['date'] for r in prices(index)],need,locked)
    if stamp!=tuple((p.stat().st_size,p.stat().st_mtime_ns) for p in (cash_file,index_file)):
        raise ValueError('Forward files changed')
    return result


def minimum_history(strategy):
    if strategy.definition.key() not in KEYS:
        raise ValueError('Unsupported strategy')
    p = strategy.definition.p
    # _MonthlyFactor._eligible requires index >= longest lag + 1.
    # skip is the endpoint inside the lookback, not another window.
    return max(200, 15, max(p['lookback'],p.get('vol_n',0))+2)


def snapshot(strategy, day, histories, length):
    ctx = {'market_up':{day:True}}  # isolate stock selection, hold the index filter constant
    snap = {}
    for symbol, bars in histories.items():
        tail = bars[-length:]
        if not tail or tail[-1]['d']!=day:
            raise ValueError('Window must end at the signal close')
        snap[symbol] = len(tail)-1,tail,strategy.prepare(tail,ctx)
    eligible = sorted(s for s,(i,_,features) in snap.items() if strategy._eligible(i,features))
    picks = [(s.instrument,s.features['score'],s.stop_distance) for s in strategy.select(day,snap,ctx)]
    if any(not math.isfinite(v) for row in picks for v in row[1:]):
        raise ValueError('Nonfinite signal')
    return eligible,picks


def compare(strategy, cohorts, history):
    minimum = minimum_history(strategy)
    normal = warmup.required_bars(strategy)+5
    mismatches, skipped = [], []
    n = picks = comparisons = shorter = 0
    for day,symbols in sorted(cohorts.items()):
        sample = {}
        for symbol in sorted(symbols):
            dates,bars = history[symbol]
            end = bisect_right(dates,day)
            if end<normal or dates[end-1]!=day:
                skipped.append([str(day),symbol])
                continue
            sample[symbol]=bars[end-normal:end]
        if not sample:
            continue
        ref = snapshot(strategy,day,sample,normal)
        reduced = snapshot(strategy,day,sample,minimum)
        if ref != reduced:
            mismatches.append(str(day))
        if ref != snapshot(strategy,day,sample,minimum-1):
            shorter += 1
        n+=len(sample)
        comparisons+=1
        picks+=len(ref[1])
    return dict(reference_bars=normal,minimum=minimum,months=comparisons,stock_windows=n,
                picks=picks,skipped=skipped,mismatch_dates=mismatches,one_bar_short_changes=shorter)


def audit(base):
    import pyarrow.parquet as pq
    if experiments.verify():
        raise ValueError('Experiment chain failed')
    protocol,sha=runner.load_protocol()
    period=protocol['periods']['development']
    window=[period['signals_from'],period['signals_to']]
    records=experiments.read()
    cohorts=defaultdict(set)
    refs={}
    for key in KEYS:
        r=next(r for r in reversed(records) if r.get('strategy')==key and
               r.get('kind') in ('development','revision_development'))
        if (r['fingerprint']!=registry.REGISTRY[key].DEFINITION.fingerprint()
                or r['engine_version']!=runner.sim.ENGINE_VERSION or r['protocol_sha256']!=sha):
            raise ValueError('Stale record')
        refs[key]=r['id']
        for day,symbol in load_signals(base/'qdata',r,window):
            cohorts[day].add(symbol)
    first=date.fromisoformat(protocol['data']['first_bar'])
    last=date.fromisoformat(window[1])
    if last>=date.fromisoformat(protocol['periods']['holdout']['signals_from']):
        raise ValueError('Holdout overlap')
    names=sorted(set.union(*cohorts.values()))
    file=base/'qdata/processed/cash_eq_adjusted.parquet'
    digest=hashlib.sha256(file.read_bytes()).hexdigest()
    bars=defaultdict(list)
    table=pq.read_table(file,columns=['symbol','date','high','low','close'],
                        filters=[('date','>=',first),('date','<=',last),('symbol','in',names)])
    for row in table.to_pylist():
        bars[row['symbol']].append(dict(d=row['date'],h=row['high'],l=row['low'],c=row['close']))
    history={}
    for symbol,series in bars.items():
        series.sort(key=lambda x:x['d'])
        dates=[b['d'] for b in series]
        if len(dates)!=len(set(dates)) or not first<=dates[0]<=dates[-1]<=last:
            raise ValueError('Invalid cash dates')
        history[symbol]=(dates,series)
    if hashlib.sha256(file.read_bytes()).hexdigest()!=digest:
        raise ValueError('Inputs changed')
    return dict(records=refs,window=window,protocol_sha256=sha,source_sha256=digest,
                scope='Pooled recorded EQ signals only, index filter fixed on. No universe or P&L validation.',
                strategies={k:compare(registry.REGISTRY[k](),cohorts,history) for k in KEYS})
