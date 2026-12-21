import datetime as dt
from copy import deepcopy

from india_quant.research.momentum_trend_filter import MomentumTrendFilter, MomentumAffordable, screen, END
from india_quant.strategy import registry


def test_stock_trend_filter_uses_only_completed_history():
    strategy = MomentumTrendFilter()
    prices = [100 + i*.2 + (i%3)*.05 for i in range(300)]
    original = strategy._score(252, {'c':prices}, {})
    assert original > 0
    changed = prices[:253] + [1]*47
    assert strategy._score(252, {'c':changed}, {}) == original
    prices[252] = 20
    assert strategy._score(252, {'c':prices}, {}) is None
    assert strategy._score(249, {'c':prices}, {}) is None


def test_negative_momentum_excluded_even_after_late_recovery():
    prices = [200-i*.4 + (i%3)*.1 for i in range(252)] + [250]
    assert MomentumTrendFilter()._score(252, {'c':prices}, {}) is None
    assert MomentumTrendFilter().definition.fingerprint() != registry.get('mom2_lowvol').definition.fingerprint()
    assert registry.status_for(MomentumTrendFilter().definition) is None


def test_screen_does_not_accept_an_incomplete_replay():
    control={'start':'2020-06-30','end':str(END),'total_return_pct':10,'sharpe':1,'max_drawdown_pct':4}
    result={'covered_through':END,'stopped':None,'missing_sessions':[], 'stale_marks':[], 'corporate_action_assumptions':[],
            'account':dict(control,total_return_pct=11,sharpe=1.1,max_drawdown_pct=3)}
    assert all(screen(result,{'account':control},{'metrics':control}).values())
    bad=deepcopy(result);bad['missing_sessions']=['2021-01-01']
    assert not screen(bad,{'account':control},{'metrics':control})['complete']


def test_affordability_uses_raw_signal_close_not_adjusted_or_future_price():
    strategy=MomentumAffordable();day=dt.date(2020,7,1)
    def snap(raw):
        bars=[{'d':day-dt.timedelta(days=252-i),'c':100+i*.2+(i%3)*.05,'h':150,'cr':raw} for i in range(253)]
        bars.append({'d':day+dt.timedelta(days=1),'c':10,'h':10,'cr':1})
        return 252,bars,strategy.prepare(bars,{})
    signals=strategy.select(day,{'AFFORDABLE':snap(1750),'TOO_EXPENSIVE':snap(1751),'NO_RAW':snap(None)}, {})
    assert [s.instrument for s in signals]==['AFFORDABLE']
    assert registry.status_for(strategy.definition) is None
