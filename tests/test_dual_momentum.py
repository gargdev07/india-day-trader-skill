import datetime as dt

from india_quant.research.dual_momentum import simulate


def bars():
    start = dt.date(2019, 10, 1)
    return [{"date": start + dt.timedelta(days=i),
             "prices": {"NIFTYBEES": {"open": 100, "close": 100 + i},
                        "GOLDBEES": {"open": 100, "close": 100}}} for i in range(280)]


def test_rotation_uses_only_completed_closes():
    original = bars()
    altered = bars()
    first = next(i for i, b in enumerate(altered) if b["date"] >= dt.date(2020, 7, 1))
    altered[first]["prices"]["GOLDBEES"]["close"] = 10000
    assert simulate(original)["fills"][0] == simulate(altered)["fills"][0]


def test_passive_buys_once():
    result = simulate(bars(), passive=True)
    assert len(result["fills"]) == 1
    assert result["fills"][0]["symbol"] == "NIFTYBEES"
    assert result["fees"] > 0
