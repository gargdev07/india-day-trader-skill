import datetime as dt
import math

import pytest

from india_quant.research.portfolio_robustness import month_pairs, block_diagnostic, evaluate


def series(growth, count=24):
    return [(dt.date(2020,12,31),100.)]+[(dt.date(2021+i//12,1+i%12,28),100*(1+growth)**(i+1)) for i in range(count)]


def test_relative_returns_compound_and_constant_edge():
    stock, control = series(.02), series(.01)
    result=evaluate(stock,control)
    assert result['months']==24 and result['outperforming_months']==24
    assert result['relative_total_pct']==pytest.approx(100*((1.02/1.01)**24-1))
    for b in result['block_resampling']:
        assert b['relative_annualized_pct_p025']==pytest.approx(100*((1.02/1.01)**12-1))
        assert b['resamples_positive_fraction']==1


def test_mismatched_dates_or_invalid_marks_fail():
    a=series(.01)
    with pytest.raises(ValueError): month_pairs(a,a[:-1])
    with pytest.raises(ValueError): month_pairs(a,[(d,0) for d,_ in a])
    with pytest.raises(ValueError): month_pairs(a[::-1],a[::-1])


def test_block_determinism_equal_path_and_invalid_window():
    a=series(.01)
    result=evaluate(a,a)
    assert result['outperforming_months']==0 and result['relative_total_pct']==0
    values=[math.sin(i)/100 for i in range(24)]
    assert block_diagnostic(values,3,draws=50)==block_diagnostic(values,3,draws=50)
    with pytest.raises(ValueError): block_diagnostic(values,25)
