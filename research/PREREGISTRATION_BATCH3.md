# Pre-registration, batch 3 (16 Nov 2026)

Written, hashed and locked (`research/strategy_lock.json`) **before any run** of the versions below. The protocol is unchanged: version 19 (`config/research/protocol.json`, locked 13 Nov 2026). Every v1 record stays in the registry untouched, and each v1 status stays REJECTED.

## 1. Scanner setups, version 2: the minimum-price rule without look-ahead

**Strategies:** breakout_20d@2, bull_flag@2, reclaim_ma20@2, oversold@2, oversold_bounce@2.

**Why.** In v1, the Rs 50 minimum price is tested on the split-adjusted close. An adjusted close on date D depends on splits and bonuses made after D. The v1 causality audits flagged this with the price-scale test, with 59 to 90 signals per strategy affected:

| strategy | audit |
| --- | --- |
| breakout_20d | E00068 |
| bull_flag | E00069 |
| oversold | E00092 |
| oversold_bounce | E00093 |
| reclaim_ma20 | E00094 |

**The only change.** The minimum price reads the as-traded (unadjusted) close of the signal day: `close_raw` from `cash_eq_adjusted.parquet`, carried on every research bar as `cr`. Everything else stays as in v1:

* setup rules;
* ATR stop (1.5 x ATR 14);
* target (2R) and the 5-session time exit;
* universe;
* costs;
* sizing.

**Tests.** Each strategy is run through the protocol's development stage. Validation follows only on a development PASS. The holdout is opened only after a validation PASS, and needs a committed tree.

**Expectation, stated in advance.** No material change. v1 lost after costs on about 13,000 trades (breakout_20d), and the rule touches under 1 % of signals. v2 exists to remove the bias, not to find an edge.

## 2. opt_bull_put_spread, version 2

**The rules are exactly the same as v1** (fingerprints differ only by version).

**History.**

| record | what happened |
| --- | --- |
| v1 development | passed |
| v1 validation (E00027) | FAILED on PBO 0.41 |
| data revision E00261 (corrected expiry dates) | passed every validation check, PBO 0.238 |

The protocol does not let a revision move a status, so v1 stays REJECTED.

**Disclosure (selection risk).**

* This version is registered because the revision passed. The development period (2020-07 to 2025-10) has been seen twice, so a v2 development or validation PASS is not independent evidence.
* The only independent test is the sealed holdout, 2025-11-01 to 2026-10-30, run once.
* The protocol allows that run only after a validation PASS, and only from a committed git tree. Committing is outside this pass's authority (the user forbade git commits), so the holdout cannot be run here.

**Tests.** The development stage, then validation on PASS, recorded as new experiments of kind `development` and `validation` for `opt_bull_put_spread@2`.

## What does not change

* No gate, cost, slippage or liquidity assumption is relaxed.
* No v1 record is altered.
* No status moves except through the registry's own transitions:
  1. v1 REJECTED;
  2. v2 RESEARCH (this document is the evidence);
  3. the protocol's result.
