"""In-memory research broker with monthly portfolio loss accounting.

This models one dedicated portfolio. Daily loss and drawdown checks remain
those of PaperBroker. It is unavailable to the live and persistent brokers.
"""

from ..paper.broker import PaperBroker, State


class PortfolioCycleState(State):
    def __init__(self):
        super().__init__()
        self.last_cycle = None

    def _book(self, *args, **kwargs):
        streak, streaks = self.streak, dict(self.streaks)
        super()._book(*args, **kwargs)
        # Individual exits remain in the ledger and closed-trade records.
        self.streak, self.streaks = streak, streaks

    def _on_portfolio_cycle(self, p, at):
        self.last_cycle = p["month"]
        self.streak = self.streak + 1 if p["return"] < 0 else 0
        self.streaks[p["strategy"]] = self.streak


class PortfolioCycleBroker(PaperBroker):
    def __init__(self, strategy, **kwargs):
        super().__init__(":memory:", **kwargs)
        self.state = PortfolioCycleState()
        self.cycle_strategy = strategy

    def close_portfolio_cycle(self, month, opening_equity, closing_equity, now):
        """Record a completed month once, using its last observed close."""
        if opening_equity <= 0 or closing_equity < 0:
            raise ValueError("invalid portfolio cycle equity")
        if self.state.last_cycle and month <= self.state.last_cycle:
            raise ValueError("portfolio cycles must be strictly ordered")
        self._emit(now, "portfolio_cycle", month=month, strategy=self.cycle_strategy,
                   **{"return": closing_equity / opening_equity - 1})
        if (self.state.streaks[self.cycle_strategy] >= self.limits["strategy_max_consecutive_losses"]
                and self.cycle_strategy not in self.state.suspended):
            self._emit(now, "strategy_suspended", strategy=self.cycle_strategy,
                       reason="%d losing portfolio months in a row" % self.state.streak)
