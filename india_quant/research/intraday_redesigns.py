"""Fixed research-only intraday alternatives. No order permissions or fetch."""
import datetime as dt
import math
from .. import costs
from . import afternoon_direction as A


def _history(c, prior, earliest, latest):
    if not earliest <= c['start'].time() < latest or len(prior)<6:
        return None
    rows=prior+[c]
    if rows[0]['start'].time()!=dt.time(9,15):return None
    if any(b['start']-a['start']!=dt.timedelta(minutes=5) for a,b in zip(rows,rows[1:])):return None
    if not all(A.valid_bar(b) for b in rows):return None
    return rows


def _costed(c,stop,target,reason):
    ref=c['c']; entry=ref*1.001; risk=entry-stop
    if not 0<stop<ref<target or risk<=0:return None
    qty=int(min(1000/risk,100000/entry))
    if not qty:return None
    fee=costs.round_trip('cash_intraday',c['start'].date(),entry*qty,target*.999*qty)[0]
    if (fee+qty*(entry-ref+target*.001))/(qty*risk)>.20:return None
    return {'entry_ref':ref,'stop':stop,'target':target,'reason':reason}


def _vwap(rows):
    s=v=0; out=[]
    for i,b in enumerate(rows):
        vol=b.get('v')
        if not isinstance(vol,(float,int)) or not math.isfinite(vol) or vol<=0:
            if i!=0:return None
        else:
            s+=(b['h']+b['l']+b['c'])/3*vol; v+=vol
        out.append(s/v if v else None)
    return out


def vwap_trend_pullback(c,prior,params):
    rows=_history(c,prior,dt.time(10),dt.time(12))
    if rows is None:return None
    vw=_vwap(rows)
    if vw is None:return None
    def setup(i):
        if rows[i]['start'].time()<dt.time(10) or i<6 or None in (vw[i],vw[i-6],*vw[i-4:i]):return False
        return (vw[i]>vw[i-6] and all(rows[j]['c']>vw[j] for j in range(i-4,i-1))
                and rows[i-1]['c']<vw[i-1] and rows[i]['c']>max(vw[i],rows[i]['o']))
    i=len(rows)-1
    if not setup(i) or any(setup(j) for j in range(6,i)):return None
    stop=min(rows[i-1]['l'],c['l'])-.05
    return _costed(c,stop,c['c']+2*(c['c']-stop),'Rising VWAP, confirmed trend pullback and reclaim')


def failed_breakdown(c,prior,params):
    rows=_history(c,prior,dt.time(9,45),dt.time(12))
    if rows is None:return None
    hi=max(b['h'] for b in rows[:6]); lo=min(b['l'] for b in rows[:6]); target=(hi+lo)/2
    def setup(i):
        return rows[i-1]['c']<lo<rows[i]['c'] and rows[i]['c']>rows[i]['o']
    i=len(rows)-1
    if not setup(i) or any(setup(j) for j in range(6,i)):return None
    stop=min(rows[i-1]['l'],c['l'])-.05
    if target-c['c']<1.5*(c['c']-stop):return None
    return _costed(c,stop,target,'Opening-range breakdown failed; confirmed bullish reclaim')


RULES={'vwap_trend_pullback':vwap_trend_pullback,'failed_breakdown':failed_breakdown}
