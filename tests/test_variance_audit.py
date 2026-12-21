import copy
import datetime as dt

import pytest

from india_quant.research import variance_audit, variance_managed


def test_audit_reconciles_and_rejects_changed_fees():
    start = dt.date(2022, 1, 1)
    bars = [{"date": start + dt.timedelta(days=i), "open": 100 + i / 10,
             "close": 100 + i / 10} for i in range(100)]
    result = variance_managed.simulate(bars, start=bars[30]["date"], end=bars[-1]["date"])
    assert variance_audit.reconcile(bars, result)["fills"] > 0
    changed = copy.deepcopy(result)
    changed["fills"][0]["fee"] += 1
    with pytest.raises(ValueError, match="fee mismatch"):
        variance_audit.reconcile(bars, changed)


@pytest.mark.parametrize("fault", ["missing_decision", "missing_fill", "wrong_size", "extra_fill", "wrong_metric"])
def test_audit_rejects_faults_in_full_replay(fault):
    first = dt.date(2022, 1, 1)
    bars = [{"date": first + dt.timedelta(days=i), "open": 100 + i / 10,
             "close": 100 + i / 10} for i in range(100)]
    result = variance_managed.simulate(bars, start=bars[30]["date"], end=bars[-1]["date"])
    changed = copy.deepcopy(result)
    if fault == "missing_decision":
        changed["decisions"].pop()
    elif fault == "missing_fill":
        changed["fills"].pop(0)
    elif fault == "wrong_size":
        changed["fills"][0]["units"] += 1
    elif fault == "extra_fill":
        changed["fills"].append(changed["fills"][-1])
    else:
        changed["metrics"]["sharpe"] = -99
    with pytest.raises(ValueError):
        variance_audit.reconcile(bars, changed)
