"""Matched holding-date attribution for all five frozen legacy hypotheses, not portfolio returns."""
import csv
import datetime as dt
import gzip
import hashlib
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

from . import data as D, pbo_portfolio as P
from ..data.store import RawStore


def compare(rows, index):
    result=[]; missing=0
    for r in rows:
        entry=dt.date.fromisoformat(r['entry_date']); exit=dt.date.fromisoformat(r['exit_date'])
        # Quote at index open on the entry session; exit close is a fixed date-matched proxy, not exact stop timing.
        try:
            cost_basis=float(r['entry'])*float(r['shares']); net=float(r['net'])
            o=index[entry]['open']; c=index[exit]['close']
            if not all(math.isfinite(x) for x in (cost_basis,net,o,c)) or min(cost_basis,o,c)<=0:
                raise ValueError('invalid price or cost basis')
        except (KeyError,ValueError,TypeError):
            missing+=1;continue
        actual=100*net/cost_basis; control=100*(c/o-1)
        result.append((r['signal_date'][:4],actual,control,actual-control))
    def summarize(xs):
        return {'matched_trades':len(xs),'mean_net_trade_return_pct':statistics.mean(x[1] for x in xs) if xs else None,
                'mean_index_gross_return_pct':statistics.mean(x[2] for x in xs) if xs else None,
                'mean_excess_pp':statistics.mean(x[3] for x in xs) if xs else None,
                'positive_excess_share':statistics.mean(x[3]>0 for x in xs) if xs else None}
    groups=defaultdict(list)
    for x in result:groups[x[0]].append(x)
    return {**summarize(result),'unmatched_trades':missing,'by_signal_year':{y:summarize(g) for y,g in sorted(groups.items())}}


def build(root):
    _, artifacts=P.verified_runs()
    store=RawStore(root)
    _, key=D.read_index(store)
    payload=store.read('yahoo','index',key)
    r=json.loads(payload)['chart']['result'][0];q=r['indicators']['quote'][0]
    index={}
    for ts,o,c in zip(r['timestamp'],q['open'],q['close']):
        day=dt.datetime.fromtimestamp(int(ts),D.IST).date()
        if P.START<=day<=P.END and o is not None and c is not None:index[day]={'open':float(o),'close':float(c)}
    out={}
    for sid,meta in artifacts.items():
        path=Path(meta['trades_file'])
        if hashlib.sha256(path.read_bytes()).hexdigest()!=meta['trades_sha256']:
            raise ValueError('Trade artifact changed during attribution: '+sid)
        with gzip.open(path,'rt',encoding='utf-8',newline='') as fh:
            rows=list(csv.DictReader(fh))
        out[sid]={**{k:v for k,v in meta.items() if k!='trades_file'},**compare(rows,index)}
    return {'source':key,'source_sha256':hashlib.sha256(payload).hexdigest(),'window':[str(P.START),str(P.END)],
            'control':'Nifty 50 gross price return, same entry-session open to exit-session close',
            'limitations':'Equal-weight per-trade returns, overlapping periods, approximate exit time, no dividends or index trading costs. Not account returns or independent qualification.',
            'candidates':out,'promotion_allowed':False}
