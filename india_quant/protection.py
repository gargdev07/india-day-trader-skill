"""The protection band a broker puts on an algo MARKET order (fix plan B6).

Under SEBI's retail-algo framework (in force from 1 Apr 2026) a market order sent through a broker's API is converted to
a LIMIT order at the last traded price plus a band (buy) or minus it (sell). If the market has moved past that limit, the
order rests on the book or expires: it is never filled at an unbounded price. Kotak Neo's bands are in
config/paper/execution.json "algo_market_protection" (source: Kotak Neo support, read 2026-11-18).

  band(kind, price)            the band in rupees at this last price (kind: cash, futures, options); None when disabled
  limit(kind, side, last)      the protected limit price for a market order placed at last price `last`
  missed(kind, ref, open_)     True when a BUY at market placed at `ref` (the last price when it was placed: the signal
                               close for a next-open entry) could not fill at `open_` (the open is above its limit)

The same rule is used by the paper broker (quote matching and daily-bar fills) and by the research simulators' next-open
entry, so a gap beyond the band is a MISSED trade in both, never a filled one.
"""

from . import config

_CFG = {}


def settings(execution=None):
    if execution is not None:
        return execution.get("algo_market_protection") or {}
    if "x" not in _CFG:
        _CFG["x"] = config.load("paper/execution.json").get("algo_market_protection") or {}
    return _CFG["x"]


def band(kind, price, execution=None):
    s = settings(execution)
    if not s.get("enabled") or price is None or price <= 0:
        return None
    for upper, b in s[kind]:
        if upper is None or price < upper:
            return float(b["inr"]) if isinstance(b, dict) else price * float(b) / 100.0
    return None


def limit(kind, side, last, execution=None):
    b = band(kind, last, execution)
    if b is None:
        return None
    return last + b if side == "BUY" else last - b


def missed(kind, ref, open_, execution=None):
    lim = limit(kind, "BUY", ref, execution)
    return lim is not None and open_ > lim + 1e-9
