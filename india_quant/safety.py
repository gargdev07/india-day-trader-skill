"""The live-trading lock.

Live execution is outside this project's scope. This constant is the single
switch, it is False, and no configuration file, environment variable or CLI
flag can turn it on: changing it requires an explicit code change with its own
review. The skills that could reach a broker (trader-broker, trader-risk)
carry the same constant and refuse "paper": false while it is False.
"""

LIVE_TRADING_ENABLED = False


class LiveTradingDisabled(RuntimeError):
    """Raised when anything asks for live execution while the lock is off."""


def assert_paper(paper_flag):
    """Raise unless the request is for paper (simulated) trading."""
    if paper_flag is not True and not LIVE_TRADING_ENABLED:
        raise LiveTradingDisabled(
            "live trading is disabled in this build (LIVE_TRADING_ENABLED = False); "
            "set \"paper\": true. Live execution is out of scope.")
    return True
