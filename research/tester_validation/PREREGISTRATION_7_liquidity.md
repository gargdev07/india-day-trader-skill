# Pre-registration 7: execution-liquidity policy

Written 2026-11-11 **before the policy's effect on any strategy's results was measured**. The policy is `config/execution/liquidity.json`
(version 1). The implementation is `india_quant/liquidity.py`, engine version 5 and protocol v17. The aim is executable sizing and honest
execution costs, **not better results**. No strategy's entry or exit rule, gate threshold, period or status changes, and the holdout is not read.

## Baseline (read-only, `liquidity_baseline.json`)

- **Stocks:** 5 orders over 1 % of their own session's volume, on 3 trades, all `volatility_expansion` in **GOLDBETA**, a gold ETF in
  the stock universe. A cap known at decision time (1 % of the 20-session median) would bind on one of the three. The other two breach
  because volume fell on the order's own session, which no decision-time rule can see.
- **Options:** 42 flagged **leg** orders on 39 trades, 31 distinct contract orders (the two tsmom strategies share contracts). All
  are exits: 40 below the strategy's `min_contracts`, 2 with no trade in the decision session. No entry is flagged.
- **"41"** in an earlier message was an arithmetic slip; 42 is the computed count.
- **Flag level:** stocks per order (one each way); options per leg order.

## Why these numbers

Every number already existed in the protocol, and none was chosen by its effect on returns:
- **1 % participation:** the research fill gate's threshold since protocol v13.
- **Lookbacks:** a 20-session baseline, with 60 sessions reported as the robustness comparison.
- **Residual and thin slippage:** the protocol's stress levels (10 bps cash, 200 bps options).
- **Cost scenarios:** the protocol's execution, stress and info levels, read as base, adverse and severe.

With an options strategy's `min_contracts` of 100, 1 % is exactly one lot, so "thin" means the same thing in the old rule and the new one.

## The policy

**Stock entries.** Quantity = min(risk-based, capital and position cap, 1 % × median volume, 1 % × median traded value ÷ price). Medians
are taken over completed sessions up to the decision session. An order placed at the open never uses its own session's volume. Below
1 share, the entry is skipped and recorded.

**Stock exits.** An exit is never blocked. It fills up to 1 % of the median volume of the sessions completed before its session. The
rest stays open and is offered at each following session's open, with 10 bps of slippage, until it fills. Gaps, suspensions and
delistings follow engine 4's existing treatment.

**Options.** Entries are unchanged: every entry leg already has capacity for its lot. At an exit, a leg whose decision session traded
fewer contracts than give it capacity for its lots is **thin**:
- it does not fill at the planned exit;
- it fills at the close of the next session its contract trades, with 200 bps of slippage;
- if its contract doesn't trade again before expiry, it settles at intrinsic value from the forward;
- while a short leg is open, long legs of the same option type stay open with it, so no short is left uncovered.

Each leg keeps its own exit date and price (legging).

## What will be run and reported

1. Engine 5 is applied to all cash and options strategies. **A strategy is affected only if its trades change.** Affected strategies
   are revised (`revision_development`, plus `revision_validation` where the staged strategy passes performance), beside the originals.
2. For each affected strategy: trades, average net R, net P&L, profit factor, maximum drawdown and costs, before and after.
3. The base, adverse and severe scenarios, labelled **estimated**.
4. The 60-session lookback as a robustness comparison, reported only.

**Pass criteria (of the implementation, not of any strategy):**
- every regression test passes;
- no strategy's verdict is changed except as reported;
- unaffected strategies' trades are identical;
- the synthetic tester validations still reproduce.
