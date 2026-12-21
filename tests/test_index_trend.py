import datetime as dt

import pytest

from india_quant.research.index_trend import simulate


def inputs():
    start = dt.date(2024, 1, 1)
    index = [(start + dt.timedelta(days=i), 100 + i) for i in range(205)]
    bars = [{"date": start + dt.timedelta(days=i), "open": 100, "close": 100}
            for i in range(200, 205)]
    return bars, index


def test_signal_never_uses_same_day_close():
    bars, index = inputs()
    original = simulate(bars, index, trend=True)
    altered = list(index)
    altered[200] = (altered[200][0], 1)
    changed = simulate(bars, altered, trend=True)
    assert original["fills"][0] == changed["fills"][0]
    assert original["fees"] > 0


def test_passive_buys_once_and_rejects_missing_warmup():
    bars, index = inputs()
    assert len(simulate(bars, index, trend=False)["fills"]) == 1
    with pytest.raises(ValueError, match="200 completed"):
        simulate(bars, index[-5:], trend=True)


def test_falling_index_stays_in_cash():
    bars, index = inputs()
    falling = [(d, 500 - i) for i, (d, _) in enumerate(index)]
    result = simulate(bars, falling, trend=True)
    assert result["fills"] == []
    assert result["metrics"]["total_return_pct"] == 0
