"""Fixed, development-only inverse-volatility ETF sleeve and matched controls."""
import argparse
import datetime as dt
import json
import math
from pathlib import Path
from statistics import stdev

from .. import costs
from . import dual_momentum, portfolio, variance_managed

SYMBOLS = dual_momentum.SYMBOLS
START, END = variance_managed.START, variance_managed.END
LOOKBACK, ALLOCATION = 63, 0.175
MODES = ('risk_balance', 'equal', 'equity', 'gold')
SHORT_MODE = 'relative_strength_21'
SHORT_CLOSES = 22


def target_weights(prior, mode):
    if mode == SHORT_MODE:
        if len(prior) != SHORT_CLOSES:
            raise ValueError('22 completed closes required')
        scores = []
        for symbol in SYMBOLS:
            px = [r['prices'][symbol]['close'] for r in prior]
            if any(not math.isfinite(p) or p <= 0 for p in px):
                raise ValueError('invalid close')
            scores.append(px[-1]/px[0])
        share = .5 if scores[0]==scores[1] else (2/3 if scores[0]>scores[1] else 1/3)
        return {SYMBOLS[0]:ALLOCATION*share,SYMBOLS[1]:ALLOCATION*(1-share)}
    if mode not in MODES:
        raise ValueError('unknown allocation rule')
    if mode != 'risk_balance':
        w = {'equal': (0.5, 0.5), 'equity': (1, 0), 'gold': (0, 1)}[mode]
    else:
        if len(prior) != LOOKBACK + 1:
            raise ValueError('64 completed closes required')
        vol = []
        for s in SYMBOLS:
            px = [r['prices'][s]['close'] for r in prior]
            if any(not math.isfinite(p) or p <= 0 for p in px):
                raise ValueError('invalid close')
            v = stdev(math.log(b/a) for a, b in zip(px, px[1:]))
            if not math.isfinite(v) or v <= 0:
                raise ValueError('positive realised volatility required')
            vol.append(v)
        # For two assets with positive volatility, w1*sigma1 = w2*sigma2.
        w = (vol[1]/sum(vol), vol[0]/sum(vol))
    return {s: ALLOCATION*x for s, x in zip(SYMBOLS, w)}


def simulate(bars, mode, *, start=START, end=END, capital=100000.0, slippage_bps=5, fee_multiplier=1):
    if not (START <= start <= end <= END and math.isfinite(capital) and capital > 0
            and math.isfinite(slippage_bps) and 0 <= slippage_bps < 10000
            and math.isfinite(fee_multiplier) and fee_multiplier > 0):
        raise ValueError('invalid development window or execution assumptions')
    if mode not in MODES+(SHORT_MODE,):
        raise ValueError('unknown allocation rule')
    if any(a['date'] >= b['date'] for a, b in zip(bars, bars[1:])):
        raise ValueError('bars must be strictly ordered')
    if any(not math.isfinite(r['prices'][s][k]) or r['prices'][s][k] <= 0
           for r in bars for s in SYMBOLS for k in ('open', 'close')):
        raise ValueError('invalid ETF price')
    indices = [i for i, r in enumerate(bars) if start <= r['date'] <= end]
    prior_count = SHORT_CLOSES if mode==SHORT_MODE else LOOKBACK+1
    if not indices or indices[0] < prior_count:
        raise ValueError(f'evaluation needs {prior_count} prior completed closes')
    cash, qty = capital, dict.fromkeys(SYMBOLS, 0)
    peak, paused, daily_pause, month = capital, False, False, None
    equity = [(bars[indices[0]]['date'] - dt.timedelta(days=1), capital)]
    fills, decisions, fees, turnover = [], [], 0.0, 0.0
    for i in indices:
        r = bars[i]; day = r['date']; current = (day.year, day.month)
        if current != month:
            w = target_weights(bars[i-prior_count:i], mode)
            target = {s: int(equity[-1][1]*w[s]/bars[i-1]['prices'][s]['close']) for s in SYMBOLS}
            if paused or daily_pause:
                target = {s: min(qty[s], target[s]) for s in SYMBOLS}
            decisions.append({'date': day.isoformat(), 'weights': w, 'target_units': target})
            buy_cash = cash
            for side in ('sell', 'buy'):
                for s in SYMBOLS:
                    units = qty[s] - target[s] if side == 'sell' else target[s] - qty[s]
                    if units <= 0:
                        continue
                    price = r['prices'][s]['open']*(1 + (1 if side == 'buy' else -1)*slippage_bps/10000)
                    def fee(n):
                        return fee_multiplier*costs.order_costs('cash_delivery', day, side, n*price).total
                    if side == 'buy':
                        # Binary search avoids an unbounded loop after a large price gap.
                        lo, hi = 0, units
                        while lo < hi:
                            mid = (lo+hi+1)//2
                            if mid*price + fee(mid) <= buy_cash:
                                lo = mid
                            else:
                                hi = mid-1
                        units = lo
                    if not units:
                        continue
                    value, f = units*price, fee(units)
                    if side == 'sell':
                        cash += value-f; qty[s] -= units
                    else:
                        cash -= value+f; buy_cash -= value+f; qty[s] += units
                    if cash < -1e-7 or qty[s] < 0:
                        raise ValueError('negative cash or units')
                    fees += f; turnover += value
                    fills.append({'date': day.isoformat(), 'symbol': s, 'side': side, 'units': units, 'price': price, 'fee': f})
            month = current
        nav = cash + sum(qty[s]*r['prices'][s]['close'] for s in SYMBOLS)
        daily_pause = (equity[-1][1]-nav)/equity[-1][1] >= .02
        peak = max(peak, nav)
        paused = paused or (peak-nav)/peak >= .17
        equity.append((day, nav))
    return {'mode': mode, 'metrics': portfolio.metrics(equity, capital), 'fees': round(fees, 2),
            'turnover': round(turnover, 2), 'fills': fills, 'decisions': decisions, 'cash': cash, 'open_units': qty}


def reconcile(bars, result, *, capital=100000.0, slippage_bps=5, fee_multiplier=1, include_equity=False):
    """Independent fill accounting and daily mark reconstruction, including controls."""
    first = dt.date.fromisoformat(result['metrics']['start']) + dt.timedelta(days=1)
    end = dt.date.fromisoformat(result['metrics']['end'])
    if not START <= first <= end <= END:
        raise ValueError('audit window outside development')
    cash, qty, fees, turnover = capital, dict.fromkeys(SYMBOLS, 0), 0.0, 0.0
    equity = [(first-dt.timedelta(days=1), capital)]
    queue = iter(result['fills']); fill = next(queue, None)
    decisions = iter(result['decisions']); decision = next(decisions, None)
    month, peak, paused, daily_pause, count = None, capital, False, False, 0
    for i, r in enumerate(bars):
        d = r['date']
        if not first <= d <= end:
            continue
        current = (d.year, d.month)
        if current != month:
            prior_count = SHORT_CLOSES if result['mode']==SHORT_MODE else LOOKBACK+1
            if i < prior_count:
                raise ValueError('insufficient decision history')
            w = target_weights(bars[i-prior_count:i], result['mode'])
            desired = {s: int(equity[-1][1]*w[s]/bars[i-1]['prices'][s]['close']) for s in SYMBOLS}
            if paused or daily_pause:
                desired = {s: min(qty[s], desired[s]) for s in SYMBOLS}
            if decision != {'date': d.isoformat(), 'weights': w, 'target_units': desired}:
                raise ValueError('incorrect or missing decision')
            decision = next(decisions, None)
            available = cash
            for side in ('sell', 'buy'):
                for s in SYMBOLS:
                    n = (qty[s]-desired[s]) if side == 'sell' else (desired[s]-qty[s])
                    if n <= 0:
                        continue
                    px = r['prices'][s]['open']*(1 + (1 if side == 'buy' else -1)*slippage_bps/10000)
                    def charge(units):
                        return fee_multiplier*costs.order_costs('cash_delivery', d, side, units*px).total
                    if side == 'buy':
                        n = min(n, int(available/px))
                        while n and n*px+charge(n) > available:
                            n -= 1
                    if not n:
                        continue
                    f = charge(n)
                    if (fill is None or any(fill[k] != v for k,v in [('date',d.isoformat()),('symbol',s),('side',side),('units',n)])
                        or type(fill['units']) is not int or not math.isclose(fill['price'],px,rel_tol=1e-12)
                        or not math.isclose(fill['fee'],f,abs_tol=1e-8)):
                        raise ValueError('incorrect or missing fill')
                    value = n*px
                    cash += value-f if side == 'sell' else -value-f
                    qty[s] += -n if side == 'sell' else n
                    if side == 'buy': available -= value+f
                    if cash < -1e-7 or qty[s] < 0:
                        raise ValueError('negative account balance')
                    fees += f; turnover += value; count += 1
                    fill = next(queue, None)
            month = current
        nav = cash + sum(qty[s]*r['prices'][s]['close'] for s in SYMBOLS)
        daily_pause = 1-nav/equity[-1][1] >= .02
        peak = max(peak,nav); paused = paused or 1-nav/peak >= .17
        equity.append((d,nav))
    if fill is not None or decision is not None or qty != result['open_units'] or not math.isclose(cash,result['cash'],abs_tol=1e-7) or round(fees,2)!=result['fees'] or round(turnover,2)!=result['turnover'] or portfolio.metrics(equity,capital)!=result['metrics']:
        raise ValueError('account or metrics do not reconcile')
    audit = {'fills': count, 'final': round(equity[-1][1],2)}
    if include_equity:
        audit['equity'] = equity
    return audit


def load_bars(root):
    import pyarrow.parquet as pq
    import pyarrow.compute as pc
    bars = dual_momentum.load_bars(root)
    rows = pq.read_table(Path(root)/'processed'/'cash_eq_adjusted.parquet', columns=['date'],
                         filters=[('date','>=',START),('date','<=',END)])
    if set(pc.unique(rows['date']).to_pylist()) != {r['date'] for r in bars if START<=r['date']<=END}:
        raise ValueError('ETF dates do not cover cash-market dates')
    return bars


def evaluate(bars, *, candidate='risk_balance'):
    if candidate not in ('risk_balance',SHORT_MODE):
        raise ValueError('unknown candidate')
    modes = MODES if candidate=='risk_balance' else (candidate,'equal')
    result = {'evidence': 'exploratory_development_only', 'scenarios': {}}
    for label,bps,mult in [('base',5,1),('stress',20,2)]:
        def compare(start,end):
            out = {}
            for mode in modes:
                r = simulate(bars,mode,start=start,end=end,slippage_bps=bps,fee_multiplier=mult)
                out[mode] = {'metrics':r['metrics'],'fees':r['fees'],'turnover':r['turnover'],
                             'audit':reconcile(bars,r,slippage_bps=bps,fee_multiplier=mult)}
            return out
        full = compare(START,END)
        folds = {str(y):compare(dt.date(y,1,1),min(END,dt.date(y,12,31))) for y in range(2021,2026)}
        a,b = (full[m]['metrics'] for m in (candidate,'equal'))
        wins = sum(x[candidate]['metrics']['total_return_pct']>x['equal']['metrics']['total_return_pct'] for x in folds.values())
        checks = {'return':a['total_return_pct']>b['total_return_pct'],
                  'sharpe':a['sharpe'] is not None and b['sharpe'] is not None and a['sharpe']>b['sharpe'],
                  'drawdown':a['max_drawdown_pct']<=b['max_drawdown_pct'],'folds':wins>=4}
        result['scenarios'][label] = {'full':full,'folds':folds,'fold_wins':wins,'screen_checks':checks,'screen_pass':all(checks.values())}
    result['exploratory_pass'] = all(s['screen_pass'] for s in result['scenarios'].values())
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if a.output.exists():p.error('output already exists')
    r=evaluate(load_bars(a.root))
    with a.output.open('x',encoding='utf-8') as f:json.dump(r,f,indent=2)
    for label,s in r['scenarios'].items():
        print(label,{k:(v['metrics']['total_return_pct'],v['metrics']['sharpe'],v['metrics']['max_drawdown_pct']) for k,v in s['full'].items()},'fold wins',s['fold_wins'],'checks',s['screen_checks'])
    print('exploratory_pass',r['exploratory_pass'])


if __name__=='__main__':main()
