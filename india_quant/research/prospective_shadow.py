"""Observation-only audit for preregistered legacy PBO cases.

No broker, activation, strategy-status or experiment writes. The original shadow
book is a hypothetical, unconstrained per-trade record, not a portfolio backtest.
"""
import argparse
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
from ..paper.ledger import Ledger, LedgerError, GENESIS
from ..strategy import registry
from .. import calendar as cal
from ..ops import homes, REPO

PLAN = REPO / 'research' / 'prospective_pbo_2026-12-21.json'
CANDIDATES = ('frog_in_pan@1','lowvol_momentum@1','momentum_12_1@3','residual_momentum@1','trend_pullback@1')
FILES = ('india_quant/strategy/library.py','india_quant/engine/shadow.py','india_quant/engine/ohlc.py','india_quant/engine/warmup.py','config/paper/execution.json')


def local_hashes():
    return {p:hashlib.sha256((REPO/p).read_bytes()).hexdigest() for p in FILES}


def freeze(path, ledger_path, *, now=None):
    now=now or dt.datetime.now(cal.ist())
    start=(now.date()+dt.timedelta(days=1)).isoformat()
    with_path=Ledger(ledger_path,read_only=True)
    try:
        manifest={'created_at':now.isoformat(),'starts_after':now.date().isoformat(),'first_eligible_date':start,
                  'anchor_seq':with_path.seq,'anchor_hash':with_path.last,
                  'definitions':{k:registry.REGISTRY[k].DEFINITION.fingerprint() for k in CANDIDATES},
                  'code_hashes':local_hashes(),'scope':'hypothetical observation only; original rejection unchanged'}
        with Path(path).open('x',encoding='utf-8') as f:json.dump(manifest,f,indent=2);f.write('\n')
    finally:with_path.close()
    return manifest


def summarize(events, plan, as_of):
    start=plan['first_eligible_date']; as_of=str(as_of)
    candidates=set(plan['definitions']); cut=plan['anchor_seq']
    def key(p):
        s=str(p.get('strategy','')); return s if '@' in s else s+'@'+str(p.get('version','1'))
    def new(d):return isinstance(d,str) and start<=d<=as_of
    rows={k:{'signals':0,'eligible_signals':0,'gap_signals':0,'stale_signals':0,'entries':0,'closed':0,'net_r':None,'net_inr':None,'wins':0,'ambiguous':0,'open':0,'pending':0} for k in sorted(candidates)}
    events=[e for e in events if e["seq"]>cut]
    sessions={e["payload"].get("date") for e in events if e["kind"]=="shadow_session_done" and new(e["payload"].get("date"))}
    pending={}; opened={}
    for event in events:
        p=event['payload']; typ=event['kind']; day=p.get('session') or p.get('date')
        if typ=='shadow_session_done' or day not in sessions:continue
        sid=key(p); r=rows.get(sid)
        if r is None:continue
        ident=(sid,p.get('key'))
        if typ=='shadow_signal' and new(day):
            r['signals']+=1
            fresh=p.get('freshness') or {}
            if p.get('lookback_crosses_holdout_gap') is not False:r['gap_signals']+=1;continue
            if fresh.get('fresh') is not True or fresh.get('index_current') is not True or fresh.get('cash')!=day or fresh.get('index_last')!=day:
                r['stale_signals']+=1;continue
            r['eligible_signals']+=1
            if p.get('taken') is True and ident[1] is not None:
                if ident in pending or ident in opened:r['ambiguous']+=1
                else:pending[ident]=day
        elif typ=='shadow_entry_dropped' and new(day):pending.pop(ident,None)
        elif typ=='shadow_entry' and new(day):
            d=pending.pop(ident,None)
            if d is not None:
                if p.get('signal_session')==d and d<day and ident not in opened:
                    opened[ident]=day;r['entries']+=1
                else:r['ambiguous']+=1
        elif typ=='shadow_exit' and new(day):
            d=opened.pop(ident,None)
            if d is None:continue
            net=p.get('net'); rr=p.get('r_net')
            if p.get('entry_date')!=d or day<d or not all(isinstance(v,(int,float)) and math.isfinite(v) for v in (net,rr)):
                r['ambiguous']+=1;continue
            r['closed']+=1;r['wins']+=int(net>0);r['net_r']=(r['net_r'] or 0)+rr;r['net_inr']=(r['net_inr'] or 0)+net
    for (sid,_),d in opened.items():rows[sid]['open']+=1
    for (sid,_),d in pending.items():rows[sid]['pending']+=1
    for r in rows.values():
        r['avg_net_r']=r['net_r']/r['closed'] if r['closed'] else None
        r['status']='OBSERVING' if sessions else 'AWAITING_NEW_SESSIONS'
    return {'sessions':sorted(sessions),'candidates':rows,'scope':'hypothetical signal and trade diagnostics, not portfolio performance or independent release proof',
            'independent_timestamp_verified':False,'promotion_allowed':False}


def audit(path,ledger_path,as_of=None):
    plan=json.loads(Path(path).read_text(encoding='utf-8'))
    as_of=as_of or dt.datetime.now(cal.ist()).date()
    if set(plan['definitions'])!=set(CANDIDATES) or plan['code_hashes']!=local_hashes() or any(registry.REGISTRY[k].DEFINITION.fingerprint()!=fp for k,fp in plan['definitions'].items()):
        raise ValueError('frozen candidate or code mismatch; do not combine observations across rule changes')
    ledger=Ledger(ledger_path,read_only=True)
    try:
        seq=plan['anchor_seq']; row=ledger.db.execute('SELECT hash FROM events WHERE seq=?',(seq,)).fetchone()
        if (row[0] if row else GENESIS if seq==0 else None)!=plan['anchor_hash']:
            raise LedgerError('ledger does not contain frozen prefix')
        result=summarize(ledger.events(),plan,as_of)
        return {**result,'as_of':str(as_of),'first_eligible_date':plan['first_eligible_date'],'anchor_seq':seq,'ledger_chain_verified':True}
    finally:ledger.close()


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('freeze','audit'));p.add_argument('--plan',type=Path,default=PLAN);p.add_argument('--ledger',type=Path,default=homes()['daily']/'shadow'/'shadow_ledger.sqlite');args=p.parse_args()
    result=freeze(args.plan,args.ledger) if args.action=='freeze' else audit(args.plan,args.ledger)
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
