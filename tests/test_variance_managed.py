import datetime as dt

import pytest

from india_quant.research.variance_managed import MAX_WEIGHT, simulate, weight


def test_variance_reduces_weight_and_never_leverages():
    assert weight([100] * 22) == MAX_WEIGHT
    assert 0 < weight([100 if i % 2 else 110 for i in range(22)]) < MAX_WEIGHT
    with pytest.raises(ValueError):
        weight([100] * 21)


def test_decisions_use_only_completed_closes():
    first = dt.date(2022, 1, 1)
    bars = [{"date": first + dt.timedelta(days=i), "open": 100, "close": 100}
            for i in range(70)]
    start, end = bars[30]["date"], bars[-1]["date"]
    original = simulate(bars, start=start, end=end)
    changed = [dict(b) for b in bars]
    changed[30]["close"] = 120
    changed[30]["open"] = 110
    result = simulate(changed, start=start, end=end)
    assert original["decisions"][0] == result["decisions"][0]
    assert original["fees"] > 0
    assert original["decisions"][0]["weight"] <= MAX_WEIGHT


def test_passive_only_buys_once():
    first = dt.date(2022, 1, 1)
    bars = [{"date": first + dt.timedelta(days=i), "open": 100, "close": 100}
            for i in range(100)]
    result = simulate(bars, passive=True, start=bars[30]["date"], end=bars[-1]["date"])
    assert len(result["fills"]) == 1
    assert result["metrics"]["total_return_pct"] < 0
