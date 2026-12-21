"""Read-only reproduction of a recorder session's two-minute opening quote window."""
import datetime as dt
import json
from pathlib import Path

from .. import calendar as cal
from ..broker import journal as J
from ..broker.kotak import protocol as P
from .runtime import InstrumentMaster, load_intraday_config
from .ticks import ACCEPTED, ExchangeClock, TickValidator, normalize

FIELDS=('instrument','segment','token','recv','exchange_time','update_time','ltp','volume','last_qty',
        'bid','ask','bid_qty','ask_qty','upper_band','lower_band','kind','raw_exchange_time',
        'raw_update_time','source','status','fresh','trade')


def _eligible(row, session, deadline):
    if row.get('status')!=ACCEPTED or not row.get('fresh') or row.get('kind')!='quote' or row.get('segment')!='nse_cm':
        return False
    recv=cal.to_ist(dt.datetime.fromisoformat(row['recv']))
    exchange=cal.to_ist(dt.datetime.fromisoformat(row['exchange_time']))
    return session.open<=exchange<=recv<deadline


def _fields(row):
    return {k:row.get(k) for k in FIELDS}


def verify_opening_quotes(day, paths, raw_root):
    """Re-decode the raw prefix and compare every eligible normalized opening cash quote.

    No engine, broker, strategy or mutable runtime is opened. Missing/altered quotes
    are rejected even if a normalized hash was computed after the alteration.
    """
    session=cal.session(day)
    if not session or session.open is None:raise ValueError('opening session is unverified')
    deadline=session.open+dt.timedelta(minutes=2)
    cfg=load_intraday_config();clock=ExchangeClock.from_config(cfg)
    validator=TickValidator(cfg['ticks']['max_lag_seconds'],cfg['ticks']['future_tolerance_seconds'])
    master=InstrumentMaster.from_journal_home(raw_root,day)
    dividers,ack={},{}
    count=0
    for path in sorted(map(Path,paths)):
        recorded=[]
        with path.open(encoding='utf-8') as f:
            for line in f:
                row=json.loads(line)
                if row.get('recv') and cal.to_ist(dt.datetime.fromisoformat(row['recv']))>=deadline:break
                if _eligible(row,session,deadline):recorded.append(_fields(row))
        actual=[];problems=[]
        for entry in J.scan(Path(raw_root)/str(day)/path.name,problems):
            recv=dt.datetime.fromtimestamp(entry['t']/1e9,cal.ist())
            if recv>=deadline:break
            data=entry['d']
            if entry['k']==J.TEXT:
                if data.get('type') in ('auth_ok','auth_connect') and data.get('dividers'):
                    dividers={int(k):v for k,v in data['dividers'].items()}
                elif data.get('type')=='ack':
                    ack.update(data.get('symbols') or {});master.add_ack(data.get('symbols'))
            elif entry['k']==J.BINARY:
                ticks,_=P.decode_frame(data,dividers,entry['t'],ack)
                for i,raw in enumerate(ticks):
                    if raw.kind not in ('quote','index'):continue
                    n=normalize(raw,entry['t'],master.symbol(raw),clock,{'file':path.name,'line':entry['n'],'packet':i})
                    validator.check(n)
                    row=n.to_dict()
                    if _eligible(row,session,deadline):actual.append(_fields(row))
        if problems:raise ValueError('unreadable raw opening records: '+path.name)
        if actual!=recorded:
            raise ValueError(f'raw/normalized opening quote mismatch in {path.name}: {len(actual)} decoded vs {len(recorded)} recorded')
        count+=len(actual)
    return count
