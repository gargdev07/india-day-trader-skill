"""Execute one predefined cache batch, standard library only. No fetch."""
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from india_quant.research import intraday_retest as R, intraday_redesigns as N
from india_quant.intraday import research as sim


def evaluate(cache,symbols):
    bt=sim._backtest_module(); result={'symbols':symbols,'evidence':'exploratory cache only','scenarios':{}}
    data={s:{d:sim.candles(d,b) for d,b in bt.sessions((cache/(s+'-None-60d5m.json')).read_text(encoding='utf-8'),s,R.BEFORE).items()} for s in symbols}
    sessions={d for days in data.values() for d in days}
    result.update(sessions=len(sessions),first=str(min(sessions)),last=str(max(sessions)))
    for label,bps in [('base',3),('stress',10)]:
        out=result['scenarios'][label]={}
        for key,rule in N.RULES.items():
            trades,skipped=sim.backtest(rule,{},data,slip_bps=bps)
            n=len(trades); gross=sum(t['gross_r'] for t in trades); net=sum(t['net_r'] for t in trades)
            out[key]={'trades':n,'unresolved':sum(bool(t.get('unresolved')) for t in skipped),'skipped':len(skipped),
                      'avg_gross_r':gross/n if n else None,'avg_net_r':net/n if n else None,
                      'avg_fee_r':(gross-net)/n if n else None,'win_rate':sum(t['net_r']>0 for t in trades)/n if n else None}
    return result


if __name__=='__main__':
    cache=ROOT.parent/'intraday_research'/'yahoo5m'; suffix='-None-60d5m.json'
    names=sorted(p.name[:-len(suffix)] for p in cache.glob('*'+suffix)); batch=int(sys.argv[1]); selected=names[batch*8:(batch+1)*8]
    if not selected:raise SystemExit('No cache entries in batch')
    out=ROOT/'research'/'reports'/f'intraday_redesign_cache_{batch}_2026-12-21.json'
    if out.exists():raise SystemExit('Preserving existing report')
    report=evaluate(cache,selected)
    with out.open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    print(json.dumps(report,indent=2))
