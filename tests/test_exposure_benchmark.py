import datetime as dt
import pytest
from india_quant.research.exposure_benchmark import compare, reconcile
from india_quant.research.target_replay import account_sessions, cash_rows


def fixture():
    d=dt.date(2021,1,4)
    dates=[d+dt.timedelta(days=i) for i in range(4)]
    path=[{'date':str(day),'nav':100000,'stock_value':v} for day,v in zip(dates,[10000,0,0,20000])]
    bars=[{'date':day,'prices':{'NIFTYBEES':{'open':100,'close':100+i}}} for i,day in enumerate(dates)]
    return path,bars


def test_exposure_applies_only_on_next_session_and_cash_only_days():
    path,bars=fixture();result=compare(path,bars)
    assert [x['date'] for x in result['fills']]==['2021-01-05','2021-01-06']
    assert result['fills'][0]['side']=='buy' and result['fills'][1]['side']=='sell'
    assert result['open_units']==0 and result['cash_only_target_sessions']==3
    assert result['mean_target_exposure_pct']==pytest.approx(2.5)


def test_future_exposure_cannot_change_earlier_orders():
    path,bars=fixture();before=compare(path,bars)
    path[-1]['stock_value']=80000
    assert compare(path,bars)==before


def test_stress_costs_and_unmatched_or_unpriced_sessions():
    path,bars=fixture()
    assert compare(path,bars,bps=20,multiplier=2)['metrics']['final']<compare(path,bars)['metrics']['final']
    with pytest.raises(ValueError, match='sessions differ'):compare(path,bars[:-1])
    path[0]['stock_value']=None
    with pytest.raises(ValueError, match='invalid stock exposure'):compare(path,bars)


def test_account_calendar_includes_special_cash_archive_and_missing_index_date(tmp_path):
    folder=tmp_path/'validated'/'cm';folder.mkdir(parents=True)
    (folder/'2024-03-02.parquet').touch()
    (folder/'2024-02-30.parquet').touch()
    signal=[dt.date(2024,3,1),dt.date(2024,3,4)]
    assert account_sessions(tmp_path,signal)==[dt.date(2024,3,1),dt.date(2024,3,2),dt.date(2024,3,4)]


def test_raw_cash_filter_preserves_valid_series_priority(tmp_path):
    import pyarrow as pa
    import pyarrow.parquet as pq
    folder=tmp_path/'validated'/'cm';folder.mkdir(parents=True)
    day=dt.date(2024,3,2)
    rows=[{'symbol':s,'series':series,'isin':'X','open':100,'close':price,'volume':10,'valid':valid}
          for s,series,price,valid in [('AAA','BE',99,True),('AAA','EQ',100,True),('BBB','EQ',100,False),
                                      ('CCC','XX',100,True),('DDD','BZ',101,True)]]
    pq.write_table(pa.Table.from_pylist(rows),folder/(str(day)+'.parquet'))
    out=cash_rows(tmp_path,day)
    assert set(out)=={'AAA','DDD'} and out['AAA']['series']=='EQ' and out['DDD']['series']=='BZ'


@pytest.mark.parametrize('fault',['price','quantity','fee','missing','metric'])
def test_independent_audit_detects_modified_benchmark(fault):
    path,bars=fixture();result=compare(path,bars)
    assert reconcile(path,bars,result)['fills']==2
    if fault=='price':result['fills'][0]['price']+=1
    elif fault=='quantity':result['fills'][0]['units']+=1
    elif fault=='fee':result['fills'][0]['fee']+=1
    elif fault=='missing':result['fills'].pop(0)
    else:result['metrics']['final']+=1
    with pytest.raises(ValueError):reconcile(path,bars,result)


def test_incomplete_replay_persists_failed_checkpoint(tmp_path,monkeypatch):
    import json
    from india_quant.research import exposure_benchmark as m
    monkeypatch.setattr(m.etf_risk_balance,'load_bars',lambda root:[])
    monkeypatch.setattr(m.data,'load',lambda *args:None)
    monkeypatch.setattr(m.target_replay,'replay',lambda *a,**k:{'account':{},'covered_through':m.START,
                          'stopped':{'reason':'missing held mark'},'missing_sessions':[],'stale_marks':[]})
    (tmp_path/'mom2_lowvol_public_event_guards_v4_monthly_streak_2026-12-17.json').write_text('{}')
    output=tmp_path/'result.json'
    assert m.main(['--root',str(tmp_path),'--reports',str(tmp_path),'--output',str(output)])==1
    report=json.loads(output.read_text())
    assert report['completed']==[] and report['failed']==['mom2_lowvol']
    assert report['mom2_lowvol']['comparison_withheld']
