"""Broker and market-data adapters behind broker-neutral interfaces (docs/MARKET_FEED.md, docs/INTRADAY.md).

  feed.py, journal.py, kotak/{protocol,session,feed,instruments,recorder,report}.py   live market data, recorded
  orders.py, kotak/dryrun.py                                                          order interfaces: DRY RUN ONLY

Nothing in this package can transmit an order: kotak/dryrun.py builds and parses Kotak's documented order requests and
imports no network module, and no other module knows an order endpoint (tests/test_market_feed.py and
tests/test_intraday.py check both). Live trading stays locked (india_quant.safety.LIVE_TRADING_ENABLED = False).
"""
