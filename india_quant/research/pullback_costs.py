"""Development-only fee screen for recorded Trend Pullback signals. No portfolio simulation."""
import hashlib
import json
import math
from collections import Counter, defaultdict
from datetime import timedelta

from .. import costs, limits
from ..strategy import features, sim
from . import portfolio as P
from .pbo_portfolio import convert

KEY = 'trend_pullback@1'
TARIFF = 'kotak_neo:api'


def fees(segment, start, end, buy, sell):
    return (costs.order_costs(segment,start,'buy',buy,TARIFF).total
            + costs.order_costs(segment,end,'sell',sell,TARIFF).total)


def select(signals):
    """At most one idea per signal day. Use only close-time costs and ex ante risk."""
    best = {}
    for day, symbol, number, fee, risk in signals:
        if not (math.isfinite(fee) and math.isfinite(risk) and risk > 0 and 0 <= fee <= .20*risk):
            continue
        rank = (fee/risk,symbol,number)
        if day not in best or rank < best[day]:
            best[day] = rank
    return {item[2] for item in best.values()}


def strength(history):
    """Six-month momentum excluding the last month, ending at the signal bar."""
    if len(history)<127:
        return None
    start,end = history[-127]['c'],history[-22]['c']
    return end/start-1 if start>0 and end>0 else None


def strongest(signals):
    best = {}
    for day, symbol, number, score in signals:
        if score is not None and math.isfinite(score) and score>0:
            candidate = (-score,symbol,number)
            if day not in best or candidate<best[day]:
                best[day]=candidate
    return {item[2] for item in best.values()}


def study(base):
    import pyarrow.parquet as pq
    report = json.loads((base/'ops/pbo_replay_exit_series_20261222.json').read_bytes())
    ref = report['candidates'][KEY]
    _,record,path = next(x for x in P.recorded_cash_runs() if x[0]==KEY)
    if (record['id'] != ref['record'] or record['period']!='development'
            or hashlib.sha256(path.read_bytes()).hexdigest()!=ref['trades_sha256']):
        raise ValueError('Changed development trades')
    trades = P.read_trades(path)
    lo,hi = map(P._d,report['window'])
    if (str(lo),str(hi)) != ('2020-07-01','2025-10-31') or any(
            not lo<=t['signal_date']<t['entry_date']<=t['exit_date']<=hi for t in trades):
        raise ValueError('Wrong window or non-causal entry')
    source = base/'qdata/processed/cash_eq_adjusted.parquet'
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    # Match the archived portfolio snapshot. The full file includes days beyond validation.
    if digest!='145b8d65e5fef4df281ac4c5dbe3bca124de32d8e59b53d1bc1aad709671a396':
        raise ValueError('Changed replay data vintage')
    keys = {(t['symbol'],t[field]) for t in trades for field in ('signal_date','entry_date')}
    prices = {}
    bars = defaultdict(list)
    table = pq.read_table(source,columns=['symbol','date','open','high','low','close','close_raw','adj_factor'],
        filters=[('date','>=',lo-timedelta(days=300)),('date','<=',hi),
                 ('symbol','in',sorted({s for s,_ in keys}))]).sort_by([('symbol','ascending'),('date','ascending')])
    for row in table.to_pylist():
        k = row['symbol'],row['date']
        history = bars[k[0]]
        history.append(dict(h=row['high'],l=row['low'],c=row['close']))
        if k in keys:
            if k in prices or not all(math.isfinite(row[f]) and row[f]>0 for f in ('close_raw','adj_factor')):
                raise ValueError('Ambiguous or invalid price')
            prices[k] = row['close_raw'],row['adj_factor'],features.atr(history[-15:],14)[-1],row['open'],strength(history)
    lim = P.live_limits(strategy=KEY)
    capital = report['capital']*lim['capital_share']
    def size(entry,risk):
        return limits.position_size(capital,entry,entry-risk,lim,lim['max_order_qty'])
    signals = []
    leaders = []
    for t in trades:
        s,d = t['symbol'],t['signal_date']
        close,factor,atr,_,momentum = prices[s,d]
        risk = 2*atr/factor
        # Consistency check only. Entry prices must never be supplied to select().
        opening = prices[s,t['entry_date']][3]
        stop = sim.to_tick(opening-2*atr,sim.tick_size(opening),sim.ROUND_FLOOR)
        if round(opening*1.0003,2)!=t['entry'] or abs(stop-t['stop'])>1e-6:
            raise ValueError(f'Entry or stop changed: {s} {d}, {opening}, {stop}, {t["entry"]}, {t["stop"]}')
        qty = size(close,risk)
        if qty:
            leaders.append((d,s,t['n'],momentum))
            estimate = fees('cash_delivery',d,d,qty*close,qty*close)
            signals.append((d,s,t['n'],estimate,qty*risk))
    selected = select(signals)
    ranked = strongest(leaders)
    def score(ideas):
        totals = Counter()
        years = Counter()
        for t in ideas:
            a,b = t['entry_date'],t['exit_date']
            trade = convert(t,prices[t['symbol'],a][1])
            qty = size(trade['entry'],trade['entry']-trade['stop'])
            if qty==0:
                totals['no_size']+=1
                continue
            buy,sell = qty*trade['entry'],qty*trade['exit']
            charge = fees('cash_intraday' if a==b else 'cash_delivery',a,b,buy,sell)
            totals.update(dict(fills=1,gross=sell-buy,fees=charge,net=sell-buy-charge))
            years[a.year]+=sell-buy-charge
        return dict({k:round(v,2) for k,v in totals.items()},years={k:round(v,2) for k,v in sorted(years.items())})
    return dict(original_file_match=digest==record['data']['cash_eq_adjusted_sha256'],
                offered=len(trades),selected=len(selected),all_signals=score(trades),
                screened=score([t for t in trades if t['n'] in selected]),
                momentum=score([t for t in trades if t['n'] in ranked]))
