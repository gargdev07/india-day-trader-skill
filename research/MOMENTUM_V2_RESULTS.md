# Momentum v2 results (fix plan B9), 19–20 Nov 2026

Pre-registered and frozen before anything ran (`research/PREREGISTRATION_MOMENTUM_V2.md`, E00336). Scored under
protocol v22; v23 added only these grids. Each stage was run once from a committed clean tree. 1 R = 10 % of the
entry value, so +1.0 R is a +10 % trade.

| family | development (E00338-41) | validation (E00342-45) | holdout, secondary (E00347-53) | status |
| --- | --- | --- | --- | --- |
| mom2_plain (12-1) | PASS: 326 trades, +1.29 R, PF 3.33 | PASS: walk-forward +0.81 R, 5 of 5 years, 12 of 12 variants positive | PASS: 64 trades, +1.43 R (+1.41 at costs x1.5) | SUSPENDED |
| mom2_high52 (52-week high) | PASS: 708, +0.23 R, PF 1.72 | PASS: walk-forward +0.14 R, 4 of 5 years | PASS: 128, +0.13 R (+0.11) | SUSPENDED |
| mom2_lowvol (12-1 / volatility) | PASS: 346, +1.00 R, PF 3.16 | PASS: walk-forward +0.68 R, 5 of 5 years | PASS: 67, +1.27 R (+1.25) | SUSPENDED |
| mom2_residual | PASS: 855, +0.13 R, PF 1.45 | PASS: walk-forward +0.03 R, 3 of 5 years | **FAIL: 158, -0.08 R** | **REJECTED (final)** |

## How to read it

- **SUSPENDED, not approved.** The protocol moves a holdout pass to PAPER_APPROVED. The frozen pre-registration says a
  holdout pass is secondary here, because momentum_12_1@1 saw the holdout year on 1 Nov. So the three are recorded as
  SUSPENDED, until a forward paper test and the user's decision.
- **PBO is high, and only reported (v22):** plain 0.72, high52 0.89, lowvol 0.75, residual 0.50. Under v21 all four
  would have failed. Every one of the 12 variants is positive in each family. PBO then measures which variant ranks
  first out of sample, which is unstable, rather than whether an edge exists. That is the case the B8 calibration
  studied.
- **Deflated Sharpe, reported, never a gate** (monthly net-R series, development period, trial-Sharpe variance 0.071):

  | family | annualised Sharpe | DSR at N = 313 trials | N = 48 versions | N = 39 families |
  | --- | --- | --- | --- | --- |
  | plain | 1.58 | 0.000 | 0.057 | 0.089 |
  | high52 | 1.16 | 0.000 | 0.012 | 0.019 |
  | lowvol | 1.77 | 0.003 | 0.174 | 0.237 |
  | residual | 0.93 | 0.000 | 0.004 | 0.006 |

  After this many trials, no single result is strong enough on its own to rule out luck. That is why the forward test
  matters.
- **Seen before:** the earlier momentum family's results, and the holdout year's market. The variants were fixed in
  advance and not tuned.
- **Not yet done:**
  - the account-level replay (fix plan B1: CAGR, drawdown, against NIFTYBEES and the MOMOMENTUM ETF), which now
    supports these weights;
  - a forward paper book for monthly portfolios. The daily shadow book's loop has per-name stops and monthly round
    trips, so these families are kept out of it. The first forward rebalance would be 1 Dec 2026.
