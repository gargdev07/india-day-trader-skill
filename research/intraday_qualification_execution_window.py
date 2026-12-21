"""Amended historical data window; preserves original qualification and report."""
import argparse
import datetime as dt
import json
import math
import site
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
IST=dt.timezone(dt.timedelta(hours=5,minutes=30))
START,END=dt.date(2026,12,22),dt.date(2027,6,30)
AMENDMENT='research/PREREG_INTRADAY_QUALIFICATION_AMENDMENT_2026-12-21.md'
SELF='research/intraday_qualification_execution_window.py'


def load_local(start,end,symbols):
    import pyarrow.parquet as pq
    from india_quant import calendar as cal
    from india_quant.data import candle_quality as Q
    from india_quant.research import afternoon_direction as A
    history=ROOT.parent/'market_history'/'kotak'; daily=ROOT.parent/'qdata'/'processed'/'cash_eq_adjusted.parquet'
    expected=set(cal.trading_days(start,end)); quarantine=Q.load_quarantine(history)
    lo=dt.datetime.combine(start,dt.time(),IST); hi=dt.datetime.combine(end+dt.timedelta(days=1),dt.time(),IST)
    refs={(r['symbol'],r['date']):r for r in pq.read_table(daily,columns=['date','symbol','open','high','low','close','volume','adj_factor','suspect_jump'],filters=[('symbol','in',list(symbols)),('date','>=',start),('date','<=',end)]).to_pylist()}
    def bars_for(s):
        p=history/'5min'/(s+'.parquet'); days={}
        if not p.is_file():return days
        for r in pq.read_table(p,filters=[('t','>=',lo),('t','<',hi)]).to_pylist():
            t=r['t'].astimezone(IST); m=t.hour*60+t.minute-555
            if t.date() not in expected or not 0<=m<=355 or m%5 or t.second or t.microsecond:continue
            row=days.setdefault(t.date(),[None]*72)
            if row[m//5] is not None:raise ValueError('Duplicate bar')
            row[m//5]={'start':t,'o':r['o'],'h':r['h'],'l':r['l'],'c':r['c'],'v':r['v'],'quality':[]}
        return days
    data={}; coverage={}
    for s in symbols:
        good={}; days=bars_for(s)
        for d in sorted(expected):
            r=refs.get((s,d)); bars=days.get(d)
            if not r or not bars or not all(A.valid_bar(b,True) for b in bars):continue
            f=r.get('adj_factor')
            if not isinstance(f,(int,float)) or not math.isfinite(f) or f<=0 or r['suspect_jump'] or str(d) in quarantine.get(s,()):continue
            observed=[dict(b,t=b['start']) for b in bars]
            if not Q.check_day(observed,dict(r,volume_raw=r['volume']*f))['ok']:continue
            good[d]=[dict(b,**{k:b[k]/f for k in ('o','h','l','c')}) for b in bars]+[None]*3
        data[s]=good; coverage[s]={'expected':len(expected),'usable':len(good),'unavailable':len(expected)-len(good)}
    regime={}
    for d,bars in bars_for('NIFTY_50').items():
        if not all(A.valid_bar(b) for b in bars):continue
        change=bars[-1]['o']/bars[0]['o']-1
        regime[d]='up' if change>.0025 else 'down' if change<-.0025 else 'flat'
    return data,coverage,regime,len(expected)


def main():
    if not sys.flags.isolated or not sys.flags.no_site:raise SystemExit('Use python -I -S')
    def guard(event,args):
        if event.startswith(('socket.','subprocess.')) or event in ('os.system','os.startfile','os.spawn'):raise RuntimeError('Offline research only')
    sys.addaudithook(guard); sys.path[:0]=[str(ROOT),site.getusersitepackages()]
    from india_quant.research import intraday_retest as R, intraday_redesigns as N, intraday_qualification as Q
    from india_quant.intraday import research as sim
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('mode',choices=('freeze','diagnostic','prospective')); p.add_argument('--as-of',type=dt.date.fromisoformat,default=dt.datetime.now(IST).date()); args=p.parse_args()
    lock=ROOT/'research'/'intraday_qualification_execution_window_lock_2026-12-21.json'
    original=json.loads((ROOT/'research'/'intraday_qualification_lock_2026-12-21.json').read_text(encoding='utf-8'))
    hashes=Q.fingerprints()
    if original['files']!=hashes:raise SystemExit('Original frozen source/config mismatch')
    hashes.update({f:Q.hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in (AMENDMENT,SELF)})
    if args.mode=='freeze':
        if args.as_of!=dt.date(2026,12,21):raise SystemExit('Amendment freeze must predate prospective start')
        with lock.open('x',encoding='utf-8') as f:json.dump({'freeze_date':str(args.as_of),'prospective_from':str(START),'prospective_to':str(END),'files':hashes},f,indent=2)
        print('Execution-window amendment frozen');return
    if json.loads(lock.read_text(encoding='utf-8'))['files']!=hashes:raise SystemExit('Amended lock mismatch')
    if args.as_of>dt.datetime.now(IST).date():raise SystemExit('Future as-of date prohibited')
    if args.mode=='diagnostic':start,end=dt.date(2026,11,16),dt.date(2026,11,20)
    else:start,end=START,min(END,args.as_of-dt.timedelta(days=1))
    output=ROOT/'research'/'reports'/('intraday_qualification_execution_window_diagnostic_2026-12-21.json' if args.mode=='diagnostic' else f'intraday_qualification_execution_window_prospective_{args.as_of}.json')
    if output.exists():raise SystemExit('Report exists; no overwrite')
    result={'mode':args.mode,'start':str(start),'end':str(end) if end>=start else None,'window_complete':args.mode=='prospective' and end==END,'approved':False,'forward_paper_verified':False,'independent_review_verified':False,'candidates':{}}
    if end<start:data,coverage,regime,sessions={}, {},{},0
    else:data,coverage,regime,sessions=load_local(start,end,R.SYMBOLS)
    result.update(coverage=coverage,expected_sessions=sessions,regime_dates=len(regime),lock_sha256=Q.hashlib.sha256(lock.read_bytes()).hexdigest(),execution_slots=72)
    coverage_ok=sessions>0 and len(regime)==sessions and all(v['unavailable']==0 for v in coverage.values()) and len(coverage)==len(R.SYMBOLS)
    for key,rule in {'cost_aware_retest':R.retest_rule,**N.RULES}.items():
        row={}
        for label,bps in [('base',3),('stress',10)]:
            trades,skipped=sim.backtest(rule,{},data,slip_bps=bps)
            row[label]=Q.evaluate(trades,skipped,regime,coverage_ok=coverage_ok,window_complete=result['window_complete'])
        row['historical_pass']=row['base']['historical_pass'] and row['stress']['historical_pass']
        row['status']='HISTORICAL GATE PASSED; PAPER AND REVIEW REQUIRED' if row['historical_pass'] else ('AWAITING PROSPECTIVE DATA' if sessions==0 else 'INSUFFICIENT / FAILED QUALIFICATION')
        row['approved']=False; result['candidates'][key]=row
    with output.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
    print('Coverage',coverage,'regime dates',len(regime),'expected',sessions)
    for k,v in result['candidates'].items():print(k,v['status'],[(s,v[s]['trades'],v[s]['avg_net_r']) for s in ('base','stress')])


if __name__=='__main__':main()
