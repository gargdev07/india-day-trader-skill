import copy
import datetime as dt
import math

import pytest

from india_quant.research import etf_risk_balance as model


def bars():
    first = dt.date(2020,3,1)
    return [{'date':first+dt.timedelta(days=i),'prices':{
        s:{'open':p,'close':p} for s,p in [(model.SYMBOLS[0],100+i*.04+2*math.sin(i*.2)),
                                           (model.SYMBOLS[1],80+i*.03+4*math.sin(i*.3))]}}
            for i in range(250)]


def test_allocations_match_risk_contributions():
    prior=bars()[:64]; weights=model.target_weights(prior,'risk_balance')
    from statistics import stdev
    vols={s:stdev(math.log(b['prices'][s]['close']/a['prices'][s]['close']) for a,b in zip(prior,prior[1:])) for s in model.SYMBOLS}
    assert sum(weights.values()) == pytest.approx(model.ALLOCATION)
    assert weights[model.SYMBOLS[0]]*vols[model.SYMBOLS[0]] == pytest.approx(weights[model.SYMBOLS[1]]*vols[model.SYMBOLS[1]])


@pytest.mark.parametrize('mode', model.MODES)
def test_full_reconciliation_and_nonnegative_balances(mode):
    b=bars(); result=model.simulate(b,mode,end=b[-1]['date'],slippage_bps=20,fee_multiplier=2)
    assert model.reconcile(b,result,slippage_bps=20,fee_multiplier=2)['fills'] == len(result['fills'])
    assert result['cash'] >= 0 and min(result['open_units'].values()) >= 0


def test_monthly_decision_is_causal():
    b=bars(); alter=copy.deepcopy(b)
    i=next(i for i,r in enumerate(b) if r['date']==model.START)
    alter[i]['prices'][model.SYMBOLS[0]]['close'] *= 1.2
    a,c=(model.simulate(x,'risk_balance',end=b[-1]['date']) for x in (b,alter))
    assert a['decisions'][0] == c['decisions'][0]


@pytest.mark.parametrize('fault',['decision','missing_fill','size','fee','metric'])
def test_audit_rejects_corruption(fault):
    b=bars(); result=model.simulate(b,'risk_balance',end=b[-1]['date'])
    if fault=='decision': result['decisions'][0]['target_units'][model.SYMBOLS[0]] += 1
    elif fault=='missing_fill': result['fills'].pop(0)
    elif fault=='size': result['fills'][0]['units'] += 1
    elif fault=='fee': result['fills'][0]['fee'] += 1
    else: result['metrics']['sharpe']=-100
    with pytest.raises(ValueError): model.reconcile(b,result)


def test_holdout_window_rejected():
    with pytest.raises(ValueError,match='development window'):
        model.simulate(bars(),'equal',end=model.END+dt.timedelta(days=1))
