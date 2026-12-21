"""Fixed ORB retest experiment; local JSON only, no fetch or broker integration."""
import datetime as dt
import json
from pathlib import Path

from .. import costs
from ..intraday import research as sim, strategies as S

SYMBOLS = ('RELIANCE','HDFCBANK','ICICIBANK','INFY','TCS','SBIN','AXISBANK','LT')
BEFORE = dt.date(2026, 11, 14)


def retest_rule(c, prior, params):
    if c['start'].time() >= dt.time(11, 0) or len(prior) < 7:
        return None
    rows = prior + [c]
    if rows[0]['start'].time() != dt.time(9, 15):
        return None
    if any(b['start'] - a['start'] != dt.timedelta(minutes=5) for a,b in zip(rows,rows[1:])):
        return None
    hi = max(b['h'] for b in rows[:6]); lo = min(b['l'] for b in rows[:6])
    if not (0 < lo < hi):
        return None
    def qualifies(b):
        return b['l'] <= hi < b['c'] and b['c'] > b['o']
    breakout = next((k for k,b in enumerate(prior[6:],6) if b['c']>hi),None)
    if breakout is None or not qualifies(c) or any(qualifies(b) for b in prior[breakout+1:]):
        return None
    stop = (hi+lo)/2
    ref = c['c']; entry=ref*1.001
    risk = entry-stop
    qty = int(min(1000/risk,100000/entry)) if risk>0 else 0
    if not qty:
        return None
    target=ref+2*(ref-stop)
    fees=costs.round_trip('cash_intraday',c['start'].date(),entry*qty,target*.999*qty)[0]
    if (fees+qty*(entry-ref+target*.001))/(risk*qty) > .20:
        return None
    return {'entry_ref':ref,'stop':stop,'target':target,'reason':'30m breakout followed by first bullish retest; cost budget passed'}


def evaluate(cache, symbols=SYMBOLS):
    bt=sim._backtest_module()
    data={}
    for symbol in symbols:
        p=Path(cache)/(symbol+'-None-60d5m.json')
        days=bt.sessions(p.read_text(encoding='utf-8'),symbol,BEFORE)
        data[symbol]={d:sim.candles(d,bars) for d,bars in days.items()}
    sessions={d for days in data.values() for d in days}
    result={'evidence':'exploratory_only; cached Yahoo data, not a holdout or portfolio result', 'symbols':list(symbols),
            'sessions':len(sessions),'first':str(min(sessions)),'last':str(max(sessions)), 'scenarios':{}}
    for name,bps in [('base',3),('stress',10)]:
        result['scenarios'][name]={}
        for strategy,rule in [('orb15_control',S.registry_rule('orb_15m')),('cost_aware_retest',retest_rule)]:
            trades, skipped=sim.backtest(rule,{},data,slip_bps=bps)
            # No expensive resampling necessary to diagnose the short development sample.
            n=len(trades)
            gross=sum(t['gross_r'] for t in trades); net=sum(t['net_r'] for t in trades)
            result['scenarios'][name][strategy]={'trades':n,'unresolved':sum(bool(t.get('unresolved')) for t in skipped),
                'skipped':len(skipped),'avg_gross_r':round(gross/n,4) if n else None,'avg_net_r':round(net/n,4) if n else None,
                'avg_fee_r':round((gross-net)/n,4) if n else None,'win_rate':round(sum(t['net_r']>0 for t in trades)/n,4) if n else None,
                'exits':{k:sum(t['exit_reason']==k for t in trades) for k in ('target','stop','time')}}
    return result


def main():
    root=Path(__file__).resolve().parents[2]
    out=root/'research'/'reports'/'intraday_cost_aware_retest_yahoo_2026-12-21.json'
    if out.exists():raise SystemExit('Report exists; not overwriting')
    r=evaluate(root.parent/'intraday_research'/'yahoo5m')
    with out.open('x',encoding='utf-8') as f:json.dump(r,f,indent=2)
    print(json.dumps(r,indent=2))
