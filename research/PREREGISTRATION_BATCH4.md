# Pre-registration, batch 4 (16 Nov 2026)

Written, hashed and locked **before any run** of the versions below. Protocol v20 is unchanged: every gate, grid, cost, slippage, liquidity rule and period stays as it is.

## high52_trend@2 and momentum_12_1@2: the same rules, tested for the first time

**History.**

* Both were ported in Phase 1 as strategies already rejected by the original pack's go-live test (`research/RERUN_PHASE1C.md`).
* Under the protocol they only ever had **reference** runs. A reference run never enters validation, so neither has had a validation stage or a holdout run.
* On the current data and engine (protocol v20, engine 5), their development revisions pass every development check:

| strategy | record | trades | average net R | profit factor |
| --- | --- | --- | --- | --- |
| high52_trend@1 | E00291 | 2,849 | +0.127 | 1.36 |
| momentum_12_1@1 | E00296 | 508 | +0.181 | 1.50 |

**This batch.** Version 2 of each has rules **identical to v1** (parameters, entry, exit, stop, time rules); only the version number differs. Each runs through the protocol's own stages:

1. development;
2. validation, on a PASS (the pre-registered grids in `config/research/protocol.json`);
3. the single holdout run, 2025-11-01 to 2026-10-30, from a committed tree, on a validation PASS.

**Disclosure (selection risk).**

* These two were chosen **because** their development revisions passed. Development and validation therefore cannot be independent evidence.
* The holdout has never been read by either strategy, so it is the independent test.
* A failure at any stage is final for the version. No rule or gate will be changed to rescue it.

## Not re-registered, and why

**Failed validation.** These strategies failed validation on their own pre-registered checks: PBO, the bootstrap lower bound, positive years, parameter neighbours, or concentration.

* frog_in_pan, lowvol_momentum, residual_momentum, trend_pullback, low_volatility, rs_momentum, sector_momentum
* fut_basis_reversion, fut_turn_of_month, fut_vol_breakout
* oversold@2, oversold_bounce@2

Re-registering identical rules would re-run identical validation and give the same answer. Changing rules to pass it would be fitting to the data.

**Lost money after costs in development.** These have negative average net R:

* breakout_20d, bull_flag, reclaim_ma20, rvol_breakout, volatility_expansion
* fut_basis_carry, fut_donchian, fut_rsi2, fut_tsmom
* six of the options structures

Two more failed the profit-factor gate despite a slightly positive average:

* rsi2_trend: profit factor 1.04
* fut_weekly_momentum: profit factor 1.03
