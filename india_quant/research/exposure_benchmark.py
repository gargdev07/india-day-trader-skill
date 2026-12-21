"""Prior-close exposure-matched NIFTYBEES attribution, developmental only."""
import argparse
import datetime as dt
import json
import math
from pathlib import Path

from .. import costs
from ..data.atomic import publish_text
from ..strategy import registry
from . import data, runner, target_replay, portfolio, etf_risk_balance

START, END = dt.date(2020,7,1), dt.date(2025,10,31)


def compare(path, bars, *, capital=100000., bps=5., multiplier=1.):
    """Use only the previous marked strategy exposure and ETF close to size today's order."""
    if not path or not (math.isfinite(capital) and capital > 0 and 0 <= bps < 10000
                        and math.isfinite(multiplier) and multiplier >= 0):
        raise ValueError('invalid benchmark inputs')
    session_dates = [dt.date.fromisoformat(row['date']) for row in path]
    if any(a >= b for a,b in zip(session_dates, session_dates[1:])):
        raise ValueError('exposure dates not strictly increasing')
    by_day = {r['date']:r['prices']['NIFTYBEES'] for r in bars}
    if len(by_day) != len(bars) or [d for d in sorted(by_day) if session_dates[0] <= d <= session_dates[-1]] != session_dates:
        raise ValueError('ETF and strategy sessions differ')
    cash, units, fees, turnover = capital, 0, 0., 0.
    equity = [(session_dates[0]-dt.timedelta(days=1),capital)]
    weight, prev = 0., None
    records, weights = [], []
    for d, row in zip(session_dates,path):
        nav, stock = row['nav'],row['stock_value']
        if not (isinstance(nav,(int,float)) and isinstance(stock,(int,float)) and math.isfinite(nav) and math.isfinite(stock) and nav > 0 and 0 <= stock <= nav+1e-6):
            raise ValueError('invalid stock exposure on '+str(d))
        o,c = by_day[d]['open'],by_day[d]['close']
        if not all(math.isfinite(p) and p>0 for p in (o,c)):
            raise ValueError('invalid ETF price')
        wanted = int(equity[-1][1]*weight/prev) if prev else 0
        weights.append(weight)
        delta = wanted-units
        if delta:
            side = 'buy' if delta > 0 else 'sell'
            price = o*(1+(1 if delta > 0 else -1)*bps/10000)
            def charge(n):
                return multiplier*costs.order_costs('cash_delivery',d,side,n*price).total
            n = abs(delta)
            if delta > 0:
                lo,hi=0,n
                while lo<hi:
                    mid=(lo+hi+1)//2
                    if mid*price+charge(mid)<=cash:lo=mid
                    else:hi=mid-1
                n=lo
            if n:
                value,fee=n*price,charge(n)
                cash += value-fee if delta<0 else -value-fee
                units += -n if delta<0 else n
                if cash < -1e-7 or units < 0: raise ValueError('negative benchmark balance')
                fees+=fee;turnover+=value
                records.append({'date':str(d),'side':side,'units':n,'price':price,'fee':fee,'target_weight':weight})
        equity.append((d,cash+units*c))
        weight=min(1.,stock/nav);prev=c
    return {'metrics':portfolio.metrics(equity,capital),'fees':round(fees,2),'turnover':round(turnover,2),
            'mean_target_exposure_pct':100*sum(weights)/len(weights),'cash_only_target_sessions':sum(w==0 for w in weights),
            'fills':records,'open_units':units,'cash':cash}


def reconcile(path, bars, result, *, capital=100000., bps=5., multiplier=1.):
    """Reconstruct the benchmark from its recorded orders and prior-close weights."""
    by_day={str(r['date']):r['prices']['NIFTYBEES'] for r in bars}
    fills=iter(result['fills']);fill=next(fills,None)
    cash,units,fees,turnover=capital,0,0.,0.
    series=[(dt.date.fromisoformat(path[0]['date'])-dt.timedelta(days=1),capital)]
    prior_weight,prior_close=0.,None
    count=0
    for row in path:
        day=row['date'];d=dt.date.fromisoformat(day);bar=by_day[day]
        target=int(series[-1][1]*prior_weight/prior_close) if prior_close else 0
        delta=target-units
        if delta:
            side='buy' if delta>0 else 'sell';price=bar['open']*(1+(1 if delta>0 else -1)*bps/10000)
            wanted=abs(delta)
            def fee(n):return multiplier*costs.order_costs('cash_delivery',d,side,n*price).total
            if delta>0:
                # Audit from the recorded fill size, rather than using the sizing binary search.
                n=fill['units'] if fill is not None and fill['date']==day else 0
                if type(n) is not int or not 0<=n<=wanted or (n and n*price+fee(n)>cash+1e-7):
                    raise ValueError('invalid affordable size')
                if n<wanted and (n+1)*price+fee(n+1)<=cash:
                    raise ValueError('missing affordable buy quantity')
            else:n=wanted
            if n:
                f=fee(n)
                if (fill is None or fill['date']!=day or fill['side']!=side or type(fill['units']) is not int
                        or fill['units']!=n or not math.isclose(fill['target_weight'],prior_weight,abs_tol=1e-12)
                        or not math.isclose(fill['price'],price,abs_tol=1e-8) or not math.isclose(fill['fee'],f,abs_tol=1e-8)):
                    raise ValueError('incorrect benchmark fill')
                value=n*price;cash+=value-f if delta<0 else -value-f;units+=-n if delta<0 else n
                turnover+=value;fees+=f;count+=1;fill=next(fills,None)
        series.append((d,cash+units*bar['close']))
        prior_weight=min(1.,row['stock_value']/row['nav']);prior_close=bar['close']
    if (fill is not None or units!=result['open_units'] or not math.isclose(cash,result['cash'],abs_tol=1e-7)
            or round(fees,2)!=result['fees'] or round(turnover,2)!=result['turnover']
            or portfolio.metrics(series,capital)!=result['metrics']):
        raise ValueError('benchmark accounting mismatch')
    return {'fills':count,'final':round(series[-1][1],2)}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True)
    p.add_argument('--reports',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--strategy', choices=('mom2_lowvol','mom2_plain','mom2_high52'), action='append',
                   help='Repeat to replay several candidates with one dataset load');a=p.parse_args(argv)
    if a.output.exists():p.error('refusing overwrite')
    protocol,_=runner.load_protocol()
    if END>data.periods(protocol)['development'][2]:p.error('outside development')
    bars=etf_risk_balance.load_bars(a.root)
    ds=data.load(a.root,protocol,'development')
    selected=list(dict.fromkeys(a.strategy or ['mom2_lowvol']))
    out={'evidence':'historical_development_attribution_only','limitations':'Lagged exposure, ETF close-based sizes, daily rebalance with dated proxy fees, no dividends, different trade schedule. Not an independent or deployable strategy.',
         'requested_strategies':selected,'completed':[],'failed':[]}
    # Reserve a new report before replay. An interrupted later candidate must
    # not erase already reconciled results or be mistaken for a complete run.
    with a.output.open('x',encoding='utf-8') as f:json.dump(out,f,indent=2)
    for sid in selected:
        print('Replaying',sid,flush=True)
        r=target_replay.replay(a.root,ds,registry.get(sid),START,END,diagnostic_position_cap=2.5,
                              public_event_guards=True,event_guard_profile=4,monthly_portfolio_streak=True,include_exposure_path=True)
        old=json.loads((a.reports/(sid+'_public_event_guards_v4_monthly_streak_2026-12-17.json')).read_text())
        if r['covered_through']!=END or r['stopped'] or r['missing_sessions'] or r['stale_marks']:
            out[sid]={'account':r['account'],'covered_through':r['covered_through'],'stopped':r['stopped'],
                      'missing_sessions':r['missing_sessions'],'stale_marks':r['stale_marks'],'comparison_withheld':True}
            out['failed'].append(sid)
            publish_text(a.output,json.dumps(out,indent=2,default=str))
            print(sid,'incomplete portfolio replay; comparison withheld',flush=True)
            continue
        out[sid]={'account':r['account'],'previous_index_only_account':old['account'],
                  'additional_archive_sessions':r['additional_archive_sessions'],
                  'risk_events':r['risk_events'],'path':r['exposure_path'],
                  'base':compare(r['exposure_path'],bars),'stress':compare(r['exposure_path'],bars,bps=20,multiplier=2)}
        out[sid]['base']['audit']=reconcile(r['exposure_path'],bars,out[sid]['base'])
        out[sid]['stress']['audit']=reconcile(r['exposure_path'],bars,out[sid]['stress'],bps=20,multiplier=2)
        out['completed'].append(sid)
        publish_text(a.output,json.dumps(out,indent=2,default=str))
        print(sid,r['account']['total_return_pct'],out[sid]['base']['metrics']['total_return_pct'],
              'average exposure',out[sid]['base']['mean_target_exposure_pct'],flush=True)
    return int(bool(out['failed']))


if __name__=='__main__':raise SystemExit(main())
