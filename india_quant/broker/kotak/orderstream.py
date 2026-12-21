"""Offline Kotak order-stream state reducer. No WebSocket or order transport.

Feed validated frames from a caller. A disconnect or ambiguous message blocks
readiness; only a consistent account snapshot clears the disconnect requirement.
This is a diagnostic, not permission to route orders.
"""
from .. import orders as O
from . import account
from .dryrun import stream_message
from .session import KotakReportError


class Monitor:
    def __init__(self):
        self.orders={};self.seen={};self.issues=[];self.connected=False;self.reconciled=False
        self.fill_deltas=[]

    @property
    def ready(self):
        return self.connected and self.reconciled and not self.issues

    def connection(self, connected):
        self.connected=bool(connected);self.reconciled=False

    def _problem(self, reason):
        self.issues.append(reason);self.reconciled=False
        return {'accepted':False,'fill_delta':0,'reason':reason}

    def receive(self, msg):
        if not self.connected:return self._problem('update while disconnected')
        if not isinstance(msg,dict):return self._problem('malformed message')
        if msg.get('type')!='order':
            if msg.get('type')=='position':self.reconciled=False
            return {'accepted':False,'fill_delta':0,'reason':'non-order frame; position frames need reconciliation'}
        try:
            raw=msg.get('data',msg)
            if not isinstance(raw,dict):raise KotakReportError('invalid order payload')
            parsed=account._orders([raw]); ev=next(iter(parsed.values()))
            # account._orders sanitizes its snapshot; the stream timestamp is from the original frame.
            _,src=stream_message(msg); ev.update_key=src.update_key
            if not ev.update_key:raise KotakReportError('missing update timestamp')
            if ev.status==O.UNKNOWN:raise KotakReportError('unknown order status')
            if ev.status==O.WORKING and ev.filled_qty==ev.qty:raise KotakReportError('working order is fully filled')
            signature=(ev.status,ev.filled_qty,ev.qty,ev.symbol,ev.side,ev.tag,raw.get('exSeg'),raw.get('prod'),raw.get('prcTp'),raw.get('avgPrc'))
        except (KotakReportError,TypeError,ValueError,AttributeError) as exc:return self._problem(str(exc))
        prior=self.seen.get(ev.update_key)
        if prior is not None:
            if prior!=signature:return self._problem('conflicting duplicate update key')
            return {'accepted':True,'fill_delta':0,'reason':'duplicate'}
        old=self.orders.get(ev.broker_order_id)
        if old and (old.symbol!=ev.symbol or old.side!=ev.side or old.tag!=ev.tag or old.raw.get('exSeg')!=ev.raw.get('exSeg') or old.raw.get('prod')!=ev.raw.get('prod')):
            return self._problem('order identity changed')
        self.seen[ev.update_key]=signature
        delta,new=O.apply_update(self.orders,ev)
        if delta:self.fill_deltas.append((new.broker_order_id,delta))
        self.reconciled=False
        return {'accepted':True,'fill_delta':delta,'status':new.status}

    def verify_snapshot(self, first, positions, last, expected_positions, expected_order_ids):
        """Validate two stable order books and independent expected positions.

        Snapshot is supplied by a read-only caller; connection freshness and
        time bounds must be verified there. Sticky stream issues are not cleared.
        """
        self.reconciled=False
        try:
            a=account._orders(first); b=account._orders(last); p=account._positions(positions)
            if a!=b or any(o.status==O.UNKNOWN for o in b.values()):raise KotakReportError('unstable or unknown snapshot')
            if set(b)!=set(expected_order_ids):raise KotakReportError('unexpected or missing order in snapshot')
            if any(k not in b or b[k].filled_qty<o.filled_qty for k,o in self.orders.items()):raise KotakReportError('snapshot missing known order or fill')
            if any(k in b and (o.symbol,o.side,o.tag,o.raw.get('exSeg'),o.raw.get('prod'))!=(b[k].symbol,b[k].side,b[k].tag,b[k].raw.get('exSeg'),b[k].raw.get('prod')) for k,o in self.orders.items()):raise KotakReportError('snapshot identity disagreement')
            fills={}
            for o in b.values():
                k=account._key(o.raw);fills[k]=fills.get(k,0)+(o.filled_qty if o.side=='BUY' else -o.filled_qty)
            if {k:v for k,v in fills.items() if v}!=p or O.reconcile(expected_positions,p):raise KotakReportError('snapshot fills or positions disagree')
            if not self.connected or self.issues:return False
            self.orders=b;self.reconciled=True;return True
        except (KotakReportError,TypeError,ValueError,AttributeError) as exc:self._problem(str(exc));return False


class Journal:
    """Dedicated local event journal, replaying diagnostic state after a crash.

    Only normalized order and position fields are persisted. It never records
    authorization headers, session tokens or arbitrary broker payloads. A restart
    always requires a new connection and snapshot, even if replay was healthy.
    """
    _ORDER=('nOrdNo','ordSt','trdSym','exSeg','prod','trnsTp','prcTp','vldt','GuiOrdId','qty','fldQty','updRecvTm','avgPrc')
    _POSITION=('exSeg','trdSym','prod','flBuyQty','flSellQty','qty','cfBuyQty','cfSellQty')

    def __init__(self,path):
        from ...paper.ledger import Ledger
        self.ledger=Ledger(path);self.monitor=Monitor()
        try:
            for e in self.ledger.events():self._apply(e['kind'],e['payload'])
            self.monitor.connection(False)
        except Exception:
            self.ledger.close();raise

    def close(self):self.ledger.close()

    @staticmethod
    def _row(raw,fields):
        if not isinstance(raw,dict):return None
        # Reject complex values without persisting nested payloads.
        return {k:raw[k] if type(raw[k]) in (str,int,float,bool,type(None)) else None for k in fields if k in raw}

    def _apply(self,kind,p):
        if kind=='connection':return self.monitor.connection(p['connected'])
        if kind=='message':return self.monitor.receive(p['frame'])
        if kind=='snapshot':return self.monitor.verify_snapshot(p['first'],p['positions'],p['last'],p['expected_positions'],p['expected_ids'])
        raise ValueError('unknown order journal event')

    def _record(self,at,kind,p):
        e=self.ledger.append(at,kind,p)
        return self._apply(e['kind'],e['payload'])

    def connection(self,at,connected):return self._record(at,'connection',{'connected':bool(connected)})

    def message(self,at,msg):
        if not isinstance(msg,dict):frame=None
        elif msg.get('type')=='order':frame={'type':'order','data':self._row(msg.get('data',msg),self._ORDER)}
        elif msg.get('type')=='position':frame={'type':'position'}
        else:frame={'type':'other'}
        return self._record(at,'message',{'frame':frame})

    def snapshot(self,at,first,positions,last,expected_positions,expected_ids):
        # Expectations come from the caller's independent records, never the broker rows.
        if not isinstance(expected_positions,dict) or any(not isinstance(k,str) or type(v) is not int for k,v in expected_positions.items()):
            raise ValueError('invalid expected positions')
        if any(not isinstance(k,str) or not k.isascii() or not k.isdigit() for k in expected_ids):raise ValueError('invalid expected IDs')
        p={'first':[self._row(r,self._ORDER) for r in first], 'positions':[self._row(r,self._POSITION) for r in positions],
           'last':[self._row(r,self._ORDER) for r in last],'expected_positions':expected_positions,'expected_ids':sorted(expected_ids)}
        return self._record(at,'snapshot',p)
