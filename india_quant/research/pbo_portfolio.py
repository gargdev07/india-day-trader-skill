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


def verified_runs():
    """Verify exact development artifacts before any expensive market-data load."""
    if X.verify():raise ValueError('experiment history failed integrity check')
    _,sha=runner.load_protocol()
    runs={k:(r,p) for k,r,p in P.recorded_cash_runs() if k in CANDIDATES}
    if set(runs)!=set(CANDIDATES):raise ValueError('missing latest trade artifact')
    alltrades={}; metadata={}
    for key,(r,path) in runs.items():
        if r['period']!='development' or r['verdict']!='PASS' or r['engine_version']!=sim.ENGINE_VERSION or r['protocol_sha256']!=sha or r['fingerprint']!=registry.REGISTRY[key].DEFINITION.fingerprint():
            raise ValueError('stale or invalid development record: '+key)
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if digest!=r.get('trades_sha256'):
            raise ValueError('Recorded trade artifact hash mismatch: '+key)
        trades=P.read_trades(path); P._evaluation_window(trades,(START,END))
        if any(t['signal_date'] is None or not START<=t['signal_date']<=t['entry_date']<=t['exit_date']<=END for t in trades):
            raise ValueError('Trade dates outside frozen development window: '+key)
        alltrades[key]=trades;metadata[key]={'record':r['id'],'trades_sha256':digest,'trades':len(trades),'trades_file':str(path)}
    return alltrades,metadata


def coverage_errors(trades, closes, calendar):
    """Never manufacture a fill or carry a stale mark across an unexplained data gap."""
    days=set(calendar)
    if len(days)!=len(calendar) or list(calendar)!=sorted(days):
        raise ValueError('invalid session calendar order or duplicates')
    marks={}
    for symbol,(dates,values) in closes.items():
        if len(dates)!=len(values) or list(dates)!=sorted(set(dates)):
            raise ValueError('invalid mark series: '+symbol)
        marks[symbol]={d for d,v in zip(dates,values) if v is not None and math.isfinite(v) and v>0}
    missing=set()
    for t in trades:
        symbol=t['symbol']; first=t['entry_date']; last=t['exit_date']
        for d in (first,last):
            if d not in days:missing.add((symbol,d,'off-calendar trade endpoint'))
        for d in calendar:
            if first<=d<=last and d not in marks.get(symbol,set()):
                missing.add((symbol,d,'missing or invalid holding-session mark'))
    return [{'symbol':s,'date':str(d),'reason':r} for s,d,r in sorted(missing)]


def reconcile_replay(result, offered, calendar):
    """Refuse partial simulations and arithmetic failures before publishing a comparison."""
    if offered!=len(result['fills'])+len(result['refused'])+result['open_at_end']:
        raise ValueError('offered trades do not reconcile')
    if [d for d,_,_ in result['equity']]!=list(calendar):
        raise ValueError('equity sessions do not reconcile')
    if any(not math.isfinite(nav) or not math.isfinite(stock) or nav<=0 or stock<0 or stock>nav+0.01 for _,nav,stock in result['equity']):
        raise ValueError('invalid account NAV or exposure')
    _,nav,stock=result['equity'][-1]
    if abs(nav-stock-result['cash_end'])>0.01:
        raise ValueError('final NAV does not reconcile to cash and holdings')


def add_exit_marks(closes, factors, trades, rows):
    """Use validated BE/BZ marks only after an EQ entry. Never create an entry price."""
    wanted = {(t['symbol'],t['entry_date']) for t in trades}
    extra = {}
    for row in rows:
        key = row['symbol'],row['date']
        if key in wanted or key in factors or row['series'] not in ('BE','BZ') or row['suspect_jump'] is not False:
            continue
        if not all(v is not None and math.isfinite(v) and v>0 for v in (row['close'],row['adj_factor'])):
            continue
        if key in extra:raise ValueError('duplicate exit-series mark')
        extra[key]=row
    by_symbol={}
    for (sym,d),r in extra.items():
        by_symbol.setdefault(sym,[]).append((d,r['close']))
        factors[sym,d]=r['adj_factor']
    for sym,additional in by_symbol.items():
        ds,cs=closes.get(sym,([],[]))
        merged=sorted(list(zip(ds,cs))+additional)
        closes[sym]=([d for d,_ in merged],[v for _,v in merged])
    return set(extra)


def evaluate(root):
    import pyarrow.parquet as pq
    alltrades,metadata=verified_runs()
    for meta in metadata.values():meta.pop('trades_file',None)
    symbols={t['symbol'] for trades in alltrades.values() for t in trades}
    closes,calendar=P.read_closes(symbols,START,END,root)
    rows=pq.read_table(Path(root)/'processed'/'cash_eq_adjusted.parquet',columns=['date','symbol','adj_factor'],filters=[('date','>=',START),('date','<=',END),('symbol','in',sorted(symbols))]).to_pylist()
    factors={(r['symbol'],r['date']):r['adj_factor'] for r in rows}
    if len(factors)!=len(rows):raise ValueError('duplicate cash adjustment rows')
    exit_rows=pq.read_table(Path(root)/'processed'/'cash_exit_series_adjusted.parquet',
        columns=['symbol','date','series','close','adj_factor','suspect_jump'],
        filters=[('date','>=',START),('date','<=',END),('symbol','in',sorted(symbols))]).to_pylist()
    extra=add_exit_marks(closes,factors,[t for ts in alltrades.values() for t in ts],exit_rows)
    bars=E.load_bars(root)
    out={'window':[str(START),str(END)],'capital':100000,'scope':'development diagnostic, not release evidence; entry-date share units; corporate-action entitlement rounding, distributions and real fills not verified', 'candidates':{}}
    for key,trades in alltrades.items():
        metadata[key]['exit_series_marks']=len({(t['symbol'],d) for t in trades for d in calendar
            if t['entry_date']<d<=t['exit_date'] and (t['symbol'],d) in extra})
        lim=P.live_limits(strategy=key); capital=100000*lim['capital_share']; normalized=[]; missing=[]; action_intervals=0
        missing=coverage_errors(trades,closes,calendar)
        if missing:out['candidates'][key]={**metadata[key],'withheld':True,'missing':missing};continue
        for t in trades:
            factor=factors.get((t['symbol'],t['entry_date']))
            if factor is None or not math.isfinite(factor) or factor<=0:
                missing.append({'symbol':t['symbol'],'date':str(t['entry_date'])});continue
            ef=factors.get((t['symbol'],t['exit_date']))
            if ef is None or ef!=factor:action_intervals+=1
            normalized.append(convert(t,factor))
        if missing:out['candidates'][key]={**metadata[key],'withheld':True,'missing':missing};continue
        r=P.simulate(normalized,closes,calendar,lim,capital,schedule='kotak_neo:api',window=(START,END))
        reconcile_replay(r,len(trades),calendar)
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
