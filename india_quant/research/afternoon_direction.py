"""Costed one-position intraday direction proxy, development only."""
import argparse
import datetime as dt
import json
import math
from pathlib import Path
from statistics import median

from .. import costs, protection
from ..data import candle_quality as quality
from ..intraday import research as sim

SYMBOLS=('RELIANCE','HDFCBANK','ICICIBANK','INFY','TCS','SBIN','AXISBANK','LT')
START,END=dt.date(2021,11,22),dt.date(2025,10,31)
IST=dt.timezone(dt.timedelta(hours=5,minutes=30))
SIGNAL,ENTRY,EXIT=64,65,71  # 14:35, 14:40, 15:10


def load_days(home,symbol):
    import pyarrow.parquet as pq
    lo=dt.datetime.combine(START,dt.time(),IST)
    hi=dt.datetime.combine(END+dt.timedelta(days=1),dt.time(),IST)
    file=Path(home)/'5min'/(symbol+'.parquet')
    rows=pq.read_table(file,filters=[('t','>=',lo),('t','<',hi)]).to_pylist()
    out={}
    for r in rows:
        t=r['t'].astimezone(IST); minutes=t.hour*60+t.minute-555
        if minutes<0 or minutes>=375 or minutes%5 or t.second or t.microsecond: continue
        k=minutes//5; day=out.setdefault(t.date(),[None]*75)
        if day[k] is not None: raise ValueError('duplicate candle')
        day[k]={'start':t,'o':r['o'],'h':r['h'],'l':r['l'],'c':r['c'],'v':r['v'],'quality':[]}
    return out


def valid_bar(b,volume=False):
    def positive(value):
        return isinstance(value,(int,float)) and not isinstance(value,bool) and math.isfinite(value) and value>0
    return bool(b and all(positive(b.get(k)) for k in ('o','h','l','c'))
                and b['l']<=min(b['o'],b['c'])<=max(b['o'],b['c'])<=b['h']
                and (not volume or positive(b.get('v'))))


def pick(mornings):
    ranked=[]
    for s,bars in mornings.items():
        if len(bars)>=6 and all(valid_bar(b,True) for b in bars[:6]):
            ranked.append((sum(b['c']*b['v'] for b in bars[:6]),s))
    return sorted(ranked,key=lambda x:(-x[0],x[1]))[0][1] if ranked else None


def rule(c,prior,params):
    if c['start'].time()!=dt.time(14,35):return None
    return {'stop':c['c']*.99,'target':c['c']*1.02,'reason':'fixed afternoon direction proxy'}


def trade(bars,bps,multiplier):
    if bars is None or not all(valid_bar(b) for b in bars[SIGNAL:EXIT+1]):return {'unresolved':True}
    # Keep the frozen afternoon/relative-strength research contract: slipped
    # fills beyond protection are excluded, rather than capped as in the new generic model.
    # Every possible exit bar is validated above; no legacy missing-bar fallback can occur.
    path=sim.trade_path(rule,{},bars,slip_bps=bps,square_off='15:10',slip_target=True,protection=True,
                        legacy_execution=True)
    if not path or 'skipped' in path:return {'skipped':True}
    entry,stop,exit_px=path['entry'],path['stop'],path['exit']
    lim=protection.limit('cash','BUY',bars[SIGNAL]['c'])
    if lim is not None and entry>lim:return {'skipped':True}
    if path['entry_index']!=ENTRY or path['exit_index']>EXIT or entry<=stop:raise ValueError('bad execution timing')
    n=min(int(6000/entry),int(150/(entry-stop)),int(.01*median(b['v'] for b in bars[:6])))
    if n<=0:return {'skipped':True}
    d=bars[SIGNAL]['start'].date()
    gross=n*(exit_px-entry)
    fee=multiplier*costs.round_trip('cash_intraday',d,entry*n,exit_px*n)[0]
    return {'date':str(d),'units':n,'entry':entry,'exit':exit_px,'stop':stop,'gross':gross,'fees':fee,'net':gross-fee,'exit_reason':path['exit_reason']}


def load(home,root):
    import pyarrow.parquet as pq
    import pyarrow.compute as pc
    p=Path(root)/'processed'/'cash_eq_adjusted.parquet'
    market=sorted(pc.unique(pq.read_table(p,columns=['date'],filters=[('date','>=',START),('date','<=',END)])['date']).to_pylist())
    rows=pq.read_table(p,columns=['date','symbol','open','high','low','close','volume','adj_factor','suspect_jump'],filters=[('symbol','in',list(SYMBOLS)),('date','>=',START),('date','<=',END)]).to_pylist()
    ref={(r['symbol'],r['date']):r for r in rows}
    quarantine=quality.load_quarantine(home)
    data={s:load_days(home,s) for s in SYMBOLS}
    index=load_days(home,'NIFTY_50')
    return market,ref,quarantine,data,index


def get_samples(market,ref,quarantine,data,index):
    samples=[]; counts={'market_sessions':len(market),'missing_index_pair':0,'no_eligible_stock':0,
                       'selected_data_issues':{}}
    def note(reason):
        issues=counts['selected_data_issues']; issues[reason]=issues.get(reason,0)+1
    for prev,d in zip(market,market[1:]):
        idx,prior=index.get(d),index.get(prev)
        if not idx or not prior or not all(valid_bar(x) for x in idx[:6]) or not valid_bar(prior[74]):
            counts['missing_index_pair']+=1;continue
        morning={}
        for s,days in data.items():
            r=ref.get((s,d));bars=days.get(d)
            # Convert valid morning price observations to the as-traded unit
            # before ranking. The full-day quality outcome cannot choose an
            # alternative stock after the morning decision.
            if not r or not bars:continue
            f=r.get('adj_factor')
            if not isinstance(f,(int,float)) or not math.isfinite(f) or f<=0:continue
            factor=r['adj_factor']
            morning[s]=[dict(b, o=b['o']/factor,h=b['h']/factor,l=b['l']/factor,c=b['c']/factor)
                        if valid_bar(b,True) else None for b in bars[:6]]
        s=pick(morning)
        if s is None:counts['no_eligible_stock']+=1;continue
        r=ref[s,d]; bars=data[s][d]
        reason=('suspect_corporate_action' if r['suspect_jump'] else
                'quarantined_source' if str(d) in quarantine.get(s,()) else
                'invalid_ohlc_or_daily_range_mismatch' if any(b and (not valid_bar(b) or b['h']>r['high']+.1 or b['l']<r['low']-.1) for b in bars) else None)
        bad=reason is not None
        factor=r['adj_factor']
        if factor!=1 and not bad:
            observed=[dict(b,t=b['start']) for b in bars if b]
            # The existing audited source convention is adjusted prices and
            # actual traded volume. Validate alignment before restoring units.
            nse=dict(r,volume_raw=r['volume']*factor)
            bad=(not observed or not quality.check_day(observed,nse)['ok']
                 or not quality._near(max(b['h'] for b in observed),r['high'],.005)
                 or not quality._near(min(b['l'] for b in observed),r['low'],.005))
            if not bad:
                bars=[dict(b,**{k:b[k]/factor for k in ('o','h','l','c')}) if b else None for b in bars]
            else:reason='unverified_adjustment'
        if bad:note(reason)
        elif not all(valid_bar(b) for b in bars[SIGNAL:EXIT+1]):note('missing_or_invalid_execution_bar')
        # An invalid selected stock remains unresolved. No substitution.
        samples.append((d,s,idx[5]['c']>prior[74]['c'],None if bad else bars))
    counts['eligible_sessions']=len(samples)
    return samples,counts


def score(samples,bps,multiplier,conditional):
    out=[];skipped=unresolved=signals=0
    for d,s,positive,bars in samples:
        if conditional and not positive:continue
        signals+=1
        r=trade(bars,bps,multiplier)
        if 'unresolved'in r:unresolved+=1
        elif 'skipped'in r:skipped+=1
        else:out.append(dict(r,symbol=s))
    years={str(y):round(sum(t['net'] for t in out if t['date'].startswith(str(y))),2) for y in range(2022,2026)}
    return {'signals':signals,'trades':len(out),'skipped':skipped,'unresolved':unresolved,'net':round(sum(t['net'] for t in out),2),'gross':round(sum(t['gross'] for t in out),2),'fees':round(sum(t['fees'] for t in out),2),'year_net':years,'records':out}


def evaluate(home,root):
    samples,coverage=get_samples(*load(home,root))
    scenarios={}
    for name,bps,mult in [('base',3,1),('stress',10,2)]:
        a,b=(score(samples,bps,mult,conditional) for conditional in (True,False))
        checks={'positive_net':a['net']>0,'excess_net':a['net']>b['net'],'positive_years':sum(x>0 for x in a['year_net'].values())>=3,'minimum_trades':a['trades']>=100,'resolved':a['unresolved']==b['unresolved']==0}
        scenarios[name]={'conditional':a,'unconditional':b,'checks':checks,'pass':all(checks.values())}
    return {'evidence':'exploratory_development_only','window':[str(START),str(END)],'coverage':coverage,'scenarios':scenarios,'exploratory_pass':all(s['pass'] for s in scenarios.values())}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--history',type=Path,required=True);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if a.output.exists():p.error('output already exists')
    r=evaluate(a.history,a.root)
    with a.output.open('x',encoding='utf-8') as f:json.dump(r,f,indent=2)
    print('coverage',r['coverage'])
    for label,s in r['scenarios'].items():
        print(label,{k:{m:v[m] for m in ('trades','net','gross','fees','unresolved','year_net')} for k,v in s.items() if k in ('conditional','unconditional')},s['checks'])
    print('exploratory_pass',r['exploratory_pass'])


if __name__=='__main__':main()
