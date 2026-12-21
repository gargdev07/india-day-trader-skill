"""Fixed-window, read-only development portfolio replay of the five PBO hypotheses."""
import argparse
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
from . import portfolio as P, exposure_benchmark as B, etf_risk_balance as E, experiments as X, runner
from .prospective_shadow import CANDIDATES
from ..strategy import registry, sim

START, END = dt.date(2020,7,1), dt.date(2025,10,31)


def convert(trade, factor):
    """Price and risk in entry-date traded units; marks use the same basis."""
    if not math.isfinite(factor) or factor<=0:raise ValueError('invalid entry adjustment factor')
    t=dict(trade,unit_factor=factor)
    for k in ('entry','exit','stop','risk'):
        if t.get(k) is not None:t[k]/=factor
    return t


def evaluate(root):
    import pyarrow.parquet as pq
    if X.verify():raise ValueError('experiment history failed integrity check')
    _,sha=runner.load_protocol()
    runs={k:(r,p) for k,r,p in P.recorded_cash_runs() if k in CANDIDATES}
    if set(runs)!=set(CANDIDATES):raise ValueError('missing latest trade artifact')
    alltrades={}; metadata={}
    for key,(r,path) in runs.items():
        if r['period']!='development' or r['verdict']!='PASS' or r['engine_version']!=sim.ENGINE_VERSION or r['protocol_sha256']!=sha or r['fingerprint']!=registry.REGISTRY[key].DEFINITION.fingerprint():
            raise ValueError('stale or invalid development record: '+key)
        trades=P.read_trades(path); P._evaluation_window(trades,(START,END))
        alltrades[key]=trades;metadata[key]={'record':r['id'],'trades_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    symbols={t['symbol'] for trades in alltrades.values() for t in trades}
    closes,calendar=P.read_closes(symbols,START,END,root)
    rows=pq.read_table(Path(root)/'processed'/'cash_eq_adjusted.parquet',columns=['date','symbol','adj_factor'],filters=[('date','>=',START),('date','<=',END),('symbol','in',sorted(symbols))]).to_pylist()
    factors={(r['symbol'],r['date']):r['adj_factor'] for r in rows}
    if len(factors)!=len(rows):raise ValueError('duplicate cash adjustment rows')
    bars=E.load_bars(root)
    out={'window':[str(START),str(END)],'capital':100000,'scope':'development diagnostic, not release evidence; entry-date share units; corporate-action entitlement rounding, distributions and real fills not verified', 'candidates':{}}
    for key,trades in alltrades.items():
        lim=P.live_limits(strategy=key); capital=100000*lim['capital_share']; normalized=[]; missing=[]; action_intervals=0
        for t in trades:
            factor=factors.get((t['symbol'],t['entry_date']))
            if factor is None or not math.isfinite(factor) or factor<=0:
                missing.append({'symbol':t['symbol'],'date':str(t['entry_date'])});continue
            ef=factors.get((t['symbol'],t['exit_date']))
            if ef is None or ef!=factor:action_intervals+=1
            normalized.append(convert(t,factor))
        if missing:out['candidates'][key]={**metadata[key],'withheld':True,'missing':missing};continue
        r=P.simulate(normalized,closes,calendar,lim,capital,schedule='kotak_neo:api',window=(START,END))
        path=[{'date':str(d),'nav':v+(100000-capital),'stock_value':m} for d,v,m in r['equity']]
        full=[(dt.date.fromisoformat(path[0]['date'])-dt.timedelta(days=1),100000)]+[(dt.date.fromisoformat(x['date']),x['nav']) for x in path]
        account=P.metrics(full,100000)
        control=B.compare(path,bars,capital=100000); checked=B.reconcile(path,bars,control)
        out['candidates'][key]={**metadata[key],'account':account,'control':control['metrics'],'control_audit':checked,
            'excess_return_pct':round(account['total_return_pct']-control['metrics']['total_return_pct'],2),
            'offered':len(trades),'closed':len(r['fills']),'open':r['open_at_end'],'refused':len(r['refused']),
            'costs':r['costs'],'control_costs':control['fees'],'action_or_missing_exit_factor_intervals':action_intervals,'mean_exposure_pct':control['mean_target_exposure_pct']}
        print(key,account['total_return_pct'],control['metrics']['total_return_pct'],flush=True)
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if a.output.exists():p.error('output exists')
    result=evaluate(a.root)
    with a.output.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2,default=str)


if __name__=='__main__':main()
