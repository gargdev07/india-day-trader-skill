import datetime as dt

import pytest

from india_quant.paper.models import Instrument
from india_quant.research.portfolio_cycle_broker import PortfolioCycleBroker, PortfolioCycleState


def test_stock_exits_do_not_count_as_portfolio_months():
    state = PortfolioCycleState()
    state.capital = state.cash = 100000
    for symbol in ("AAA", "BBB", "CCC", "DDD"):
        instrument = Instrument(symbol, "cash")
        state._book(instrument, 10, 100, "portfolio", None, 0, "2025-01-01")
        state._book(instrument, -10, 90, "portfolio", None, 0, "2025-01-02")
    assert len(state.closed) == 4
    assert state.streak == 0
    state._on_portfolio_cycle({"month": "2025-01", "strategy": "portfolio", "return": -0.01}, None)
    assert state.streak == 1


def test_monthly_streak_suspends_and_replays():
    broker = PortfolioCycleBroker("portfolio")
    now = dt.datetime(2025, 5, 1, 10, tzinfo=dt.timezone.utc)
    try:
        broker.set_capital(100000, now)
        for month in range(1, 5):
            broker.close_portfolio_cycle("2025-%02d" % month, 100, 99, now)
        assert broker.state.streak == 4
        assert "portfolio" in broker.state.suspended
        with pytest.raises(ValueError, match="ordered"):
            broker.close_portfolio_cycle("2025-04", 100, 99, now)
        replayed = PortfolioCycleState()
        for event in broker.ledger.events():
            replayed.apply(event)
        assert replayed.streak == 4 and replayed.suspended == broker.state.suspended
    finally:
        broker.ledger.close()
