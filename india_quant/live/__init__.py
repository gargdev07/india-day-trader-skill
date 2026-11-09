"""Forward operation on end-of-day data: the forward tracker, the paper-broker bridge and the daily run.

Nothing here can reach a real broker: the bridge drives india_quant.paper only, and the paper broker refuses to start
unless live trading is disabled (india_quant.safety).
"""
