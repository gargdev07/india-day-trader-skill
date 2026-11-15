# Pre-registration, batch 5 (16 Nov 2026): momentum_12_1 version 3

Written, hashed and locked **before any run** of momentum_12_1@3.

## Why

momentum_12_1@2 (batch 4) passed development (E00330) and every validation check (E00331) but one: **PBO**.

* Bootstrap lower 5 %: +0.071 R.
* Costs x2: +0.147 R.
* Walk-forward out of sample: +0.128 R.
* Positive years: 3 of 5.
* Parameter neighbours positive: 100 %.
* Both universe halves positive.
* Without the 5 best stocks: +0.121 R.

PBO was **not computed** (value `None`). The strategy was reference-only, so the protocol never had a parameter grid for it, and PBO needs the grid's variants. That was an omission in batch 4's pre-registration, not a measurement.

v2's FAIL stands as recorded.

## What changes (only this)

* **Protocol v21** adds a validation grid for momentum_12_1: `top` 8, 10, 12 x `lookback` 189, 252, 315. It has the same shape and spacing as residual_momentum's grid.
* No gate or threshold changes. PBO is judged by the rule for strategies registered after 2026-11-11: the median of the pre-registered evaluation set must be at most 0.3.
* **momentum_12_1@3** has v1's rules exactly.

## Tests

1. Development.
2. Validation, on a PASS.
3. The single holdout, 2025-11-01 to 2026-10-30, from a committed tree, on a validation PASS.

## Disclosure

This is the third look at the development period, and the strategy was selected because it did well there. Only the holdout, which has never been read for this strategy, is independent evidence. Any failure is final; no further version will be made to rescue it.
