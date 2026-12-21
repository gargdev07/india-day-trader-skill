"""Separate six-month relative-strength diagnostic; not the interrupted full trial."""
import datetime as dt
import json
import site
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
    if not sys.flags.isolated or not sys.flags.no_site:raise SystemExit('Use python -I -S')
    def guard(event,args):
        if event.startswith(('socket.','subprocess.')) or event in ('os.system','os.startfile','os.spawn'):raise RuntimeError('Offline research only')
    sys.addaudithook(guard)
    sys.path[:0]=[str(ROOT),site.getusersitepackages()]
    from india_quant.research import intraday_relative_strength as R
    R.A.START,R.A.END=dt.date(2025,1,1),dt.date(2025,6,30)
    output=ROOT/'research'/'reports'/'intraday_relative_strength_bounded_2026-12-21.json'
    if output.exists():raise SystemExit('Preserving report')
    result=R.evaluate(ROOT.parent/'market_history'/'kotak',ROOT.parent/'qdata')
    result['evidence']='six_month_development_diagnostic_only; not full preregistered experiment'
    result.pop('exploratory_pass',None)
    for row in result['scenarios'].values():
        row.pop('pass',None)
        row['checks'].pop('positive_years',None)
    with output.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
    print(result['coverage'])
    for label,row in result['scenarios'].items():
        print(label,{name:{k:row[name][k] for k in ('trades','gross','fees','net','unresolved')} for name in ('candidate','unconditional','index_direction')})
