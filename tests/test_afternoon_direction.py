import copy
import datetime as dt
from india_quant.research import afternoon_direction as m


def bars(day,price=100,volume=10000):
    return [{'start':dt.datetime.combine(day,dt.time(9,15),m.IST)+dt.timedelta(minutes=5*i),
             'o':price,'h':price+.1,'l':price-.1,'c':price,'v':volume,'quality':[]} for i in range(75)]


def test_fixed_entry_exit_size_and_costs():
    b=bars(dt.date(2022,1,3)); t=m.trade(b,3,1)
    assert t['exit_reason']=='time'
    assert t['units']*t['entry'] <= 6000
    assert t['units']*(t['entry']-t['stop']) <=150
    assert t['net']==t['gross']-t['fees']<0
    assert m.trade(b,10,2)['net']<t['net']


def test_missing_execution_bar_is_unresolved():
    b=bars(dt.date(2022,1,3)); b[m.EXIT]=None
    assert m.trade(b,3,1)=={'unresolved':True}


def test_morning_ranking_does_not_substitute_after_late_data_error():
    prev,d=dt.date(2022,1,3),dt.date(2022,1,4)
    a,b=bars(d,100,20000),bars(d,100,10000)
    a[m.EXIT]['h']=1000
    data={'A':{d:a},'B':{d:b}}
    ref={(s,d):{'adj_factor':1,'suspect_jump':False,'high':110,'low':90} for s in data}
    idx={prev:bars(prev,100),d:bars(d,101)}
    samples,counts=m.get_samples([prev,d],ref,{},data,idx)
    assert len(samples)==1 and samples[0][1]=='A' and samples[0][3] is None
    assert m.score(samples,3,1,True)['unresolved']==1
    assert counts['selected_data_issues']=={'invalid_ohlc_or_daily_range_mismatch':1}


def test_signal_uses_only_earlier_index_observations():
    prev,d=dt.date(2022,1,3),dt.date(2022,1,4)
    a=bars(d,100); data={'A':{d:a}};ref={('A',d):{'adj_factor':1,'suspect_jump':False,'high':110,'low':90}}
    idx={prev:bars(prev,100),d:bars(d,101)}
    changed=copy.deepcopy(idx); changed[d][70]['c']=1
    assert m.get_samples([prev,d],ref,{},data,idx)[0]==m.get_samples([prev,d],ref,{},data,changed)[0]


def test_validated_split_prices_restore_traded_units():
    prev,d=dt.date(2022,1,3),dt.date(2022,1,4)
    a=bars(d,100); data={'A':{d:a}}
    ref={('A',d):{'adj_factor':.5,'suspect_jump':False,'high':100.1,'low':99.9,'open':100,'close':100,'volume':1500000}}
    idx={prev:bars(prev,100),d:bars(d,101)}
    selected=m.get_samples([prev,d],ref,{},data,idx)[0][0][3]
    assert selected[0]['c']==200 and selected[0]['v']==10000
    ref['A',d]['volume']=100000
    assert m.get_samples([prev,d],ref,{},data,idx)[0][0][3] is None
