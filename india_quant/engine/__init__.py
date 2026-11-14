"""The autonomous paper-trading engine: market events -> strategies -> signals -> risk -> orders -> paper fills ->
positions and P&L, every step recorded on the paper broker's hash-chained ledger.

PAPER ONLY. Live trading stays disabled (india_quant.safety); nothing here can reach a broker or an exchange.
Run it with python -m india_quant.engine (docs/PAPER_ENGINE.md).
"""
