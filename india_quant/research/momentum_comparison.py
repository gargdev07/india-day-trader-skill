"""Read-only diagnostics for two development trade files. No new parameter search."""
import csv
import datetime as dt
import gzip
import hashlib
import io
import math
from collections import Counter, defaultdict
from functools import lru_cache
from random import Random
from statistics import fmean

KEYS = ('lowvol_momentum@1', 'frog_in_pan@1')


def load_signals(data, record, window):
    name = record['trades_file'].replace('\\','/').split('/')[-1]
    folder = (data/'reports'/'experiments').resolve()
    path = (folder/name).resolve()
    if path.parent != folder or record['period'] != 'development':
        raise ValueError('Invalid development source')
    blob = path.read_bytes()
    if hashlib.sha256(blob).hexdigest() != record['trades_sha256']:
        raise ValueError('Trade file changed')
    lo,hi = map(dt.date.fromisoformat,window)
    signals = {}
    for row in csv.DictReader(io.StringIO(gzip.decompress(blob).decode('utf-8-sig'))):
        day,entry,exit_day = (dt.date.fromisoformat(row[k]) for k in ('signal_date','entry_date','exit_date'))
        key = day,row['symbol']
        risk = float(row['risk'])*int(row['shares'])
        net,fees = float(row['r_net']),float(row['costs'])
        if (key in signals or not lo<=day<entry<=exit_day<=hi or risk<=0 or fees<0
                or not all(map(math.isfinite,(risk,net,fees)))):
            raise ValueError('Invalid signal, date, size or cost')
        signals[key] = net,fees/risk
    if not signals or len(signals)!=record['metrics']['trades']:
        raise ValueError('Incomplete signal set')
    return signals


def summarize(signals,validation):
    metrics = validation['metrics']
    wf = metrics['walk_forward']
    selected = wf['oos']
    years = set(selected['by_year'])
    annual = defaultdict(list)
    stocks = Counter()
    for (day,symbol),(net,fee) in signals.items():
        stocks[symbol]+=net
        annual[str(day.year)].append(net)
    top = {s for s,_ in stocks.most_common(5)}
    if top != set(metrics['top5_symbols']) or not years or years!=set(wf['base_by_year']):
        raise ValueError('Validation population changed')
    for year in years:
        if round(fmean(annual[year]),4)!=wf['base_by_year'][year]:
            raise ValueError('Annual return mismatch')
    kept = [(r,c) for (_,s),(r,c) in signals.items() if s not in top]
    drop = {y:round(fmean(x for other,xs in annual.items() if other!=y for x in xs),4) for y in annual}
    return dict(strategy=validation['strategy'],fixed=round(fmean(x for y in years for x in annual[y]),4),
                selected=selected['avg_r_net'],selected_trades=selected['trades'],
                positive_years=sum(v['avg_r_net']>0 for v in selected['by_year'].values()),
                years=sorted(years),minus_five=round(fmean(r for r,c in kept),4),
                minus_five_double_cost=round(fmean(r-c for r,c in kept),4),
                leave_year_out=drop, weakest_year_removed=min(drop,key=drop.get),
                minimum=min(drop.values()),slippage_20=metrics['info_slippage_20bps']['avg_r_net'])


@lru_cache(maxsize=4)
def paired_interval(spreads):
    """Paired circular bootstrap on active monthly cohorts, three cohorts per block."""
    rng = Random(20261223)
    n = len(spreads)
    if n<6 or not all(map(math.isfinite,spreads)):
        raise ValueError('Invalid paired sample')
    estimates = []
    for _ in range(5000):
        sample = []
        while len(sample)<n:
            start = rng.randrange(n)
            sample.extend(spreads[(start+i)%n] for i in range(3))
        estimates.append(fmean(sample[:n]))
    estimates.sort()
    return [round(estimates[i],4) for i in (125,4874)]


def overlap(left,right):
    """Date and symbol matches among recorded trades. Never infer an entry filter."""
    common = left.keys() & right.keys()
    def stats(signals,keys):
        if not keys:
            return dict(count=0,mean=None,double_fees=None)
        return dict(count=len(keys),mean=round(fmean(signals[k][0] for k in keys),4),
                    double_fees=round(fmean(signals[k][0]-signals[k][1] for k in keys),4))
    def group(year):
        def within(keys):
            return [k for k in keys if year is None or k[0].year==year]
        shared = within(common)
        return dict(year=year or 'All',shared_left=stats(left,shared),shared_right=stats(right,shared),
                    left_only=stats(left,within(left.keys()-common)),right_only=stats(right,within(right.keys()-common)))
    years = sorted({k[0].year for k in left.keys()|right.keys()})
    return [group(None)]+[group(y) for y in years]


def compare_months(left,right):
    def cohorts(signals):
        groups = defaultdict(list)
        for (day,_),(net,_) in signals.items():
            groups[day.strftime('%Y-%m')].append(net)
        return {m:fmean(values) for m,values in groups.items()}
    a,b = cohorts(left),cohorts(right)
    if set(a)!=set(b) or len(a)<6:
        raise ValueError('Unmatched or insufficient monthly cohorts')
    spreads = tuple(a[m]-b[m] for m in sorted(a))
    return dict(months=len(a),wins=sum(s>0 for s in spreads),shared_signals=len(left.keys() & right.keys()),
                spread=round(fmean(spreads),4),interval=paired_interval(spreads))


def build(data,records,portfolio,window):
    accounts = {a['strategy']:a for a in portfolio}
    inputs,results = [],[]
    for key in KEYS:
        account = accounts[key]
        if account.get('withheld') or account.get('validation') not in ('FAIL','PASS'):
            return None
        dev = next(r for r in records if r['id']==account['record'])
        check = next(r for r in reversed(records) if r.get('strategy')==key
                     and r.get('kind') in ('validation','revision_validation'))
        if dev['strategy']!=key or dev['trades_sha256']!=account['trades_sha256'] or dev['data']!=check['data']:
            raise ValueError('Signal evidence mismatch')
        signals = load_signals(data,dev,window)
        results.append(summarize(signals,check))
        inputs.append(signals)
    if results[0]['years'] != results[1]['years']:
        raise ValueError('Walk-forward years differ')
    return dict(rows=results,paired=compare_months(*inputs),overlap=overlap(*inputs))
