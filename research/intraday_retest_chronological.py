"""Frozen retest chronology pilot, local Kotak parquet; no broker/network calls."""
import datetime as dt
import json
import site
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
START,END=dt.date(2025,1,1),dt.date(2025,6,30)
IST=dt.timezone(dt.timedelta(hours=5,minutes=30))


def main():
    if not sys.flags.isolated or not sys.flags.no_site:raise SystemExit('Use python -I -S')
    def guard(event,args):
        if event.startswith(('socket.','subprocess.')) or event in ('os.system','os.startfile','os.spawn'):raise RuntimeError('Offline research only')
    sys.addaudithook(guard)
    sys.path[:0]=[str(ROOT),site.getusersitepackages()]
    import pyarrow.parquet as pq
    from india_quant.research import intraday_retest as R, afternoon_direction as A
    from india_quant.intraday import research as sim, strategies as S
    from india_quant.data import candle_quality as Q
    history=ROOT.parent/'market_history'/'kotak'; qdata=ROOT.parent/'qdata'/'processed'/'cash_eq_adjusted.parquet'
    batch=int(sys.argv[1]) if len(sys.argv)>1 else 0
    if batch not in range(4):raise SystemExit('Choose a frozen batch 0–3')
    outfile=ROOT/'research'/'reports'/('intraday_retest_chronology_pilot_2026-12-21.json' if batch==0 else f'intraday_retest_chronology_batch_{batch}_2026-12-21.json')
    if outfile.exists():raise SystemExit('Preserving completed report')
    # Frozen ordered pairs, covering the preregistered eight-stock universe without selecting on results.
    symbols=R.SYMBOLS[batch*2:batch*2+2]
    rows=pq.read_table(qdata,columns=['date','symbol','open','high','low','close','volume','adj_factor','suspect_jump'],filters=[('symbol','in',list(symbols)),('date','>=',START),('date','<=',END)]).to_pylist()
    refs={(r['symbol'],r['date']):r for r in rows}; quarantine=Q.load_quarantine(history)
    data={}; coverage={}; lo=dt.datetime.combine(START,dt.time(),IST); hi=dt.datetime.combine(END+dt.timedelta(days=1),dt.time(),IST)
    for s in symbols:
        days={}
        for r in pq.read_table(history/'5min'/(s+'.parquet'),filters=[('t','>=',lo),('t','<',hi)]).to_pylist():
            t=r['t'].astimezone(IST); m=t.hour*60+t.minute-555
            if not 0<=m<375 or m%5 or t.second or t.microsecond:continue
            bars=days.setdefault(t.date(),[None]*75)
            if bars[m//5] is not None:raise ValueError('Duplicate historical bar')
            bars[m//5]={'start':t,'o':r['o'],'h':r['h'],'l':r['l'],'c':r['c'],'v':r['v'],'quality':[]}
        good={}; unavailable=0
        for (symbol,d),r in sorted(refs.items()):
            if symbol!=s:continue
            bars=days.get(d); factor=r['adj_factor']
            invalid=(not bars or not isinstance(factor,(int,float)) or factor<=0 or r['suspect_jump'] or str(d) in quarantine.get(s,()))
            if not invalid:
                observed=[dict(b,t=b['start']) for b in bars if b]
                invalid=(not observed or any(not A.valid_bar(b) or b['h']>r['high']+.1 or b['l']<r['low']-.1 for b in observed)
                         or (factor!=1 and not Q.check_day(observed,dict(r,volume_raw=r['volume']*factor))['ok']))
            if invalid:unavailable+=1;continue
            good[d]=[dict(b,**{k:b[k]/factor for k in ('o','h','l','c')}) if b else None for b in bars]
        data[s]=good; coverage[s]={'daily_reference_sessions':sum(sym==s for sym,_ in refs),'available':len(good),'unavailable':unavailable}
    report={'evidence':'Candidate-specific chronology pilot, previously researched dates; not a formal holdout or portfolio',
            'symbols':list(symbols),'period':[str(START),str(END)],'coverage':coverage,'scenarios':{}}
    for name,bps in [('base',3),('stress',10)]:
        out=report['scenarios'][name]={}
        for key,rule in [('orb15_control',S.registry_rule('orb_15m')),('cost_aware_retest',R.retest_rule)]:
            trades,skipped=sim.backtest(rule,{},data,slip_bps=bps); n=len(trades)
            out[key]={'trades':n,'unresolved':sum(bool(t.get('unresolved')) for t in skipped),
                      'avg_gross_r':sum(t['gross_r'] for t in trades)/n if n else None,
                      'avg_net_r':sum(t['net_r'] for t in trades)/n if n else None}
    with outfile.open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
