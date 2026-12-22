"""Read-only development-window attribution. Never a promotion gate or a holdout replay."""
import datetime as dt
import math
import statistics
from collections import Counter
from pathlib import Path
import json

from . import data as D
from ..data.store import RawStore


def market_window(closes, start, end):
    """Use the last observed close before start and observations through end; price-only."""
    prior = [d for d in closes if d < start]
    days = sorted(d for d in closes if start <= d <= end)
    if not prior or not days:
        return {'observations': len(days), 'available': False}
    anchor = max(prior)
    prices = [closes[d] for d in [anchor] + days]
    if any(not math.isfinite(p) or p <= 0 for p in prices):
        return {'observations': len(days), 'available': False}
    changes = [math.log(b/a) for a,b in zip(prices, prices[1:])]
    peak, dd = prices[0], 0.0
    for p in prices:
        peak = max(peak, p); dd = min(dd, p/peak-1)
    distance = sum(abs(r) for r in changes)
    return {'available': True, 'anchor': str(anchor), 'last': str(days[-1]), 'observations': len(days),
            'return_pct': round(100*(prices[-1]/prices[0]-1), 4),
            'volatility_pct': round(100*math.sqrt(252)*statistics.stdev(changes), 4) if len(changes)>1 else None,
            'drawdown_pct': round(100*dd, 4), 'up_days_pct': round(100*sum(r>0 for r in changes)/len(changes), 2),
            'trend_efficiency': round(abs(sum(changes))/distance, 4) if distance else 0.0}


def portfolio_windows(path, closes, windows):
    """Same-date NAV vs price index and prior-close risky-weight index proxy (gross, not investable)."""
    points = sorted((dt.date.fromisoformat(r['date']), float(r['nav']), float(r['stock_value'])) for r in path)
    if len({d for d,_,_ in points}) != len(points):
        raise ValueError('Duplicate portfolio dates')
    out = []
    for name,start,end in windows:
        prior = [p for p in points if p[0]<start]
        current = [p for p in points if start<=p[0]<=end]
        if not prior or not current:
            continue  # no known start NAV; do not invent one
        seq = [prior[-1]] + current; first,last=seq[0],seq[-1]
        if any(not math.isfinite(nav) or nav<=0 or not math.isfinite(stock) or not 0<=stock<=nav for _,nav,stock in seq):
            continue
        missing = [str(d) for d,_,_ in seq if d not in closes or not math.isfinite(closes[d]) or closes[d]<=0]
        ret = 100*(last[1]/first[1]-1)
        market = matched = None
        if first[0] in closes and last[0] in closes and closes[first[0]]>0 and closes[last[0]]>0:
            market = 100*(closes[last[0]]/closes[first[0]]-1)
        if not missing:
            matched = 100*(math.prod(1 + a[2]/a[1]*(closes[b[0]]/closes[a[0]]-1)
                                      for a,b in zip(seq,seq[1:]))-1)
        out.append({'window':name,'anchor':str(first[0]),'last':str(last[0]),'sessions':len(current),
                    'strategy_return_pct':round(ret,4), 'index_return_pct':round(market,4) if market is not None else None,
                    'excess_index_pp':round(ret-market,4) if market is not None else None,
                    'lagged_exposure_gross_pct':round(matched,4) if matched is not None else None,
                    'excess_exposure_gross_pp':round(ret-matched,4) if matched is not None else None,
                    'mean_prior_exposure_pct':round(100*statistics.mean(p[2]/p[1] for p in seq[:-1]),4),
                    'missing_index_dates':missing})
    return out


def validation_diagnosis(records, evidence):
    """Only the latest exact-version stage; don't count old failures repeatedly."""
    latest = {}
    for r in records:
        if r.get('kind') in ('validation','revision_validation'):
            latest[r['strategy']] = r
    out, failures, single = [], Counter(), Counter()
    targets = {r['key']:r for r in evidence}
    for key,r in sorted(latest.items()):
        gate = targets.get(key)
        if not gate:
            continue
        checks = [c['name'] for c in r.get('checks',[]) if c.get('pass') is False and c.get('gate',True)]
        stage = gate['stages'].get('validation') or {}
        current = stage.get('id')==r.get('id') and stage.get('current_engine_definition_protocol') is True
        wf = (r.get('metrics') or {}).get('walk_forward') or {}
        base = (r.get('metrics') or {}).get('base') or {}
        rejected = gate['status']=='REJECTED'
        if rejected and current:
            failures.update(checks)
            if len(checks)==1:
                single.update(checks)
        out.append({'strategy':key,'status':gate['status'],'record':r['id'],'current':current,'verdict':r.get('verdict'),
                    'base_avg_net_r':base.get('avg_r_net'),'failed_checks':checks,
                    'base_signal_year_net_r':wf.get('base_by_year',{}),
                    'selected_oos_signal_year':(wf.get('oos') or {}).get('by_year',{}),
                    'chosen_variants':wf.get('chosen',{}),'oos_avg_net_r':(wf.get('oos') or {}).get('avg_r_net')})
    development = Counter(c for r in evidence if r['status']=='REJECTED'
                          and (r['stages'].get('development') or {}).get('current_engine_definition_protocol') is True
                          for c in r['stages']['development'].get('failed_checks',[]))
    return {'strategies':out,'current_rejected_development_failures':dict(development.most_common()),
            'current_rejected_validation_failures':dict(failures.most_common()), 'sole_validation_failures':dict(single.most_common()),
            'current_rejected_validation_count':sum(r['status']=='REJECTED' and r['current'] for r in out),
            'historical_or_stale_count':sum(not r['current'] for r in out)}


def build(root, repo, protocol, records, evidence):
    lo,hi,_ = D.periods(protocol)['development']
    windows = [(str(y),max(lo,dt.date(y,1,1)),min(hi,dt.date(y,12,31))) for y in range(lo.year,hi.year+1)]
    quarters=[]
    for year in range(lo.year,hi.year+1):
        for q in range(1,5):
            start=dt.date(year,3*q-2,1)
            end=(dt.date(year,3*q+1,1) if q<4 else dt.date(year+1,1,1))-dt.timedelta(days=1)
            if max(lo,start)<=min(hi,end):
                quarters.append((f'{year} Q{q}',max(lo,start),min(hi,end)))
    sources, market, quarterly, prices = {}, {}, {}, {}
    for label,prefix in [('NIFTY 50','NSEI_'),('NIFTY BANK','NSEBANK_')]:
        try:
            bars,key = D.read_index(RawStore(root),prefix)
            closes = {r['d']:r['c'] for r in bars if r['d']<=hi}
            sources[label]=key; prices[label]=closes
            market[label]=[dict(window=name,start=str(start),end=str(end),**market_window(closes,start,end)) for name,start,end in windows]
            quarterly[label]=[dict(window=name,start=str(start),end=str(end),**market_window(closes,start,end)) for name,start,end in quarters]
        except (OSError,ValueError,RuntimeError,KeyError) as exc:
            sources[label]={'error':str(exc)}
    portfolios = []
    for sid,filename in [('mom2_plain','exposure_benchmark_plain_high52_2026-12-20.json'),('mom2_high52','exposure_benchmark_plain_high52_2026-12-20.json'),('mom2_lowvol','exposure_benchmark_lowvol_2026-12-20.json')]:
        try:
            result=json.loads((Path(repo)/'research'/'reports'/filename).read_text(encoding='utf-8-sig'))[sid]
            account=result['account']; control=result['base']['metrics']; stress=result['stress']['metrics']
            portfolios.append({'strategy':sid,'source':filename,'account_return_pct':account['total_return_pct'],
                               'costed_exposure_proxy_pct':control['total_return_pct'],'stress_proxy_pct':stress['total_return_pct'],
                               'excess_costed_proxy_pp':round(account['total_return_pct']-control['total_return_pct'],4),
                               'windows':portfolio_windows([p for p in result['path'] if dt.date.fromisoformat(p['date'])<=hi],prices.get('NIFTY 50',{}),windows+quarters)})
        except (OSError,KeyError,ValueError,TypeError) as exc:
            portfolios.append({'strategy':sid,'error':str(exc)})
    return {'purpose':'development attribution only; no gate or verdict changed','start':str(lo),'end':str(hi),
            'sources':sources,'market_windows':market,'quarterly_market_windows':quarterly,'portfolio_windows':portfolios,
            'validation':validation_diagnosis(records,evidence),
            'limitations':['Price indices omit dividends; observed sessions only, not a verified calendar coverage claim.',
                           'Net R per trade is not a percentage portfolio return; fold context is not excess return.',
                           'Both annual trade summaries group by signal year. A trade can exit in a later year.',
                           'Lagged exposure proxy is gross and uses observed prior portfolio exposure; attribution only, not an independent trading strategy.',
                           'Existing costed ETF exposure proxies use their recorded assumptions; historical development evidence is not independent qualification.']}
