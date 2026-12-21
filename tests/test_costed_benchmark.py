import datetime as dt

import pytest

from india_quant.research.costed_benchmark import buy_hold, match_volatility


def test_costs_and_slippage_reduce_flat_price_return():
    rows = [(dt.date(2022, 1, 3), 100, 1), (dt.date(2022, 1, 4), 100, 1)]
    result = buy_hold(rows)
    assert result["fees"] > 0
    assert result["metrics"]["total_return_pct"] < 0
    assert result["evidence"] == "development_diagnostic"


def test_split_preserves_value_and_fractional_entitlement_is_refused():
    dates = [dt.date(2022, 1, 3), dt.date(2022, 1, 4)]
    split = buy_hold([(dates[0], 100, 0.5), (dates[1], 50, 1)], capital=10000, allocation=0.2,
                     slippage_bps=0)
    flat = buy_hold([(dates[0], 100, 1), (dates[1], 100, 1)], capital=10000, allocation=0.2,
                    slippage_bps=0)
    assert split["metrics"]["final"] == flat["metrics"]["final"]
    with pytest.raises(ValueError, match="fractional"):
        buy_hold([(dates[0], 100, 1), (dates[1], 150, 1.5)], capital=10000, allocation=0.2,
                 slippage_bps=0)


def test_rejects_unsorted_or_invalid_prices():
    day = dt.date(2022, 1, 3)
    with pytest.raises(ValueError, match="increasing"):
        buy_hold([(day, 100, 1), (day, 101, 1)])
    with pytest.raises(ValueError, match="invalid price"):
        buy_hold([(day, 100, 1), (day + dt.timedelta(days=1), 0, 1)])


def test_volatility_match_is_capped_and_labeled_diagnostic():
    day = dt.date(2022, 1, 3)
    rows = [(day + dt.timedelta(days=i), p, 1) for i, p in enumerate([100, 110, 95, 105])]
    cap = buy_hold(rows, capital=10000000)["metrics"]["volatility_pct"]
    matched = match_volatility(rows, cap / 2, capital=10000000)
    assert matched["matched"] and matched["allocation"] <= 0.175
    assert "diagnostic" in matched["limitations"]
    assert not match_volatility(rows, cap * 2, capital=10000000)["matched"]
