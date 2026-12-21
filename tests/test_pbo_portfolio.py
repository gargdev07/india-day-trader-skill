import datetime as dt
import pytest
from india_quant.research import portfolio as P
from india_quant.research.pbo_portfolio import convert
from india_quant import costs


def test_whole_share_entry_unit_and_adjusted_mark():
    d=dt.date(2024,1,2);days=[d,d+dt.timedelta(days=1),d+dt.timedelta(days=2)]
    t=dict(n=0,symbol='AAA',entry_date=d,exit_date=days[-1],entry=50.,stop=45.,exit=55.,risk=5.,exit_why='rule')
    n=convert(t,.5)
    assert n['entry']==100 and n['stop']==90 and n['exit']==110
    result=P.simulate([n],{'AAA':(days,[50.,52.5,55.])},days,P.protocol_limits(),100000)
    assert result['fills'][0]['shares']==100
    charge=costs.order_costs('cash_delivery',d,'buy',10000).total
    assert result['equity'][1][1]==pytest.approx(100000+500-charge)
    assert result['equity'][1][2]==10500
    assert t['entry']==50.


def test_invalid_factor_refused():
    with pytest.raises(ValueError):convert({'entry':100},0)
