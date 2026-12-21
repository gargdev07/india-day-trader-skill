from india_quant.broker.kotak.orderstream import Monitor


def row(status='open',filled=0,stamp='1'):
    return {'nOrdNo':'123','ordSt':status,'trdSym':'ABC-EQ','exSeg':'nse_cm','prod':'MIS','trnsTp':'B','prcTp':'L','vldt':'DAY','GuiOrdId':'IQtest','qty':'10','fldQty':str(filled),'updRecvTm':stamp}


def frame(**kw):return {'type':'order','data':row(**kw)}


def test_duplicate_late_unknown():
    m=Monitor();m.connection(True)
    assert m.receive(frame(filled=3))['fill_delta']==3
    assert m.receive(frame(filled=3))['fill_delta']==0
    assert m.receive(frame(filled=2,stamp='old'))['fill_delta']==0
    assert m.receive(frame(status='unrecognized',filled=8,stamp='2'))['fill_delta']==0
    assert not m.ready and m.orders['123'].filled_qty==3


def test_conflicting_duplicate():
    m=Monitor();m.connection(True);m.receive(frame(filled=1))
    assert not m.receive(frame(filled=4))['accepted']
    assert m.orders['123'].filled_qty==1 and not m.ready


def test_disconnect_and_snapshot_reconcile():
    m=Monitor();m.connection(True);assert m.verify_snapshot([],[],[],{},set())
    assert m.ready;m.connection(False);assert not m.ready
    m.connection(True);assert not m.ready
    assert m.verify_snapshot([],[],[],{},set()) and m.ready
    assert m.receive(frame(filled=3))['fill_delta']==3 and not m.ready
    pos=[{'exSeg':'nse_cm','trdSym':'ABC-EQ','prod':'MIS','flBuyQty':'3','flSellQty':'0','qty':'3'}]
    assert m.verify_snapshot([row(filled=3)],pos,[row(filled=3)],{'nse_cm|ABC-EQ|MIS':3},{'123'}) and m.ready
    assert not m.verify_snapshot([],[],[],{},set()) and not m.ready


def test_unexpected_working_order_blocks_even_when_flat():
    m=Monitor();m.connection(True)
    assert not m.verify_snapshot([row()],[],[row()],{},set())
    assert not m.ready


def test_journal_replays_fill_and_requires_reconnect(tmp_path):
    from india_quant.broker.kotak.orderstream import Journal
    path=tmp_path/'orders.sqlite';at='2026-12-21T09:30:00+05:30'
    j=Journal(path);j.connection(at,True)
    f=frame(filled=3);f['data']['token']='fake-secret-test'
    assert j.message(at,f)['fill_delta']==3
    assert 'fake-secret-test' not in str(list(j.ledger.events()))
    j.close();j=Journal(path)
    try:
        assert j.monitor.orders['123'].filled_qty==3 and not j.monitor.ready
        j.connection(at,True);assert j.message(at,f)['fill_delta']==0
        assert j.ledger.verify()==[]
    finally:j.close()
