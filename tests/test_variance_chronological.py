import datetime as dt
import math

from india_quant.research.variance_chronological import evaluate


def test_future_prices_cannot_change_prior_calibrated_allocation():
    first = dt.date(2020, 5, 1)
    last = dt.date(2025, 10, 31)
    bars = []
    for i in range((last - first).days + 1):
        day = first + dt.timedelta(days=i)
        if day.weekday() >= 5:
            continue
        px = 100 + i * 0.05 + 2 * math.sin(i * 0.4)
        bars.append({'date': day, 'open': px, 'close': px})
    baseline = evaluate(bars)
    changed = [dict(b) for b in bars]
    for b in changed:
        if b['date'] >= dt.date(2025, 1, 1):
            b['open'] *= 1.2
            b['close'] *= 1.2
    altered = evaluate(changed)
    assert baseline['folds'][:4] == altered['folds'][:4]
    assert baseline['folds'][4]['passive_allocation'] == altered['folds'][4]['passive_allocation']
