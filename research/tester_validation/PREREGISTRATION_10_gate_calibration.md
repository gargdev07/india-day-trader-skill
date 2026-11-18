# Tester validation 10: calibrating the gates (fix plan B8)

Written and committed on 2026-11-18 **before this study was run**. Nothing below changes after seeing a result. The
gates are not edited by this study: it measures them, and proposes protocol v22 from the measurements by the rule
fixed here. Adopting v22 is the user's decision.

**The questions.**
1. How often does the current gate stack (protocol v21) pass a strategy with **no** edge (the false-positive rate)?
2. How often does it pass a strategy with a **real** edge of a known Sharpe ratio (the power; 1 - the false-negative
   rate)?
3. Is PBO near 0.5 when every grid variant has the same real edge (the audit's claim)?
4. What would a deflated-Sharpe gate do instead?

## Method

- **The gate under test** is the real one: `judge_development` and `judge_validation` in
  `india_quant/research/runner.py`, protocol v21 unchanged, real costs (zerodha_nse), the real engine. Every check's
  outcome is recorded on every run, development and validation both, even after a failure.
- **The markets** are `india_quant/research/synthetic.py`'s (120 stocks, 2019 to Oct 2025, ~1.5 % daily volatility, a
  shared market factor). The strategy is `syn_event` (buy after a volume spike, 5-session hold, 2 x ATR stop) with its
  nine-variant grid (`synthetic.GRIDS`); every variant trades the same planted edge.
- **The edge in Sharpe terms.** "Sharpe" here is the annualised Sharpe ratio of the strategy's monthly result on a
  fixed-risk account (net R summed by exit month, every month of the development period 2020-07 to 2025-10, empty
  months 0, x sqrt(12)), **net of costs**.
  - A **pilot** maps edge to Sharpe: edge_pct in {0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.6} at event_prob 1 %, seeds 3000 to
    3019, base rules only. The mean Sharpe per edge, linearly interpolated, gives the edge_pct for each target Sharpe
    0.5, 0.8, 1.0 and 1.5. A target beyond the pilot's range is reported as not reached and dropped.
  - **Sharpe 0** is edge_pct 0: no predictable return at all (its net Sharpe is below 0, because of costs).
- **Seeds:** 2000 to 2199 for every level, so markets are paired across levels.
- **Two more noise cases**, 100 seeds each (2000 to 2099): `syn_random` (coin-flip entries) on the Sharpe-1.0 market, and
  on the edge-0 market.

## What is recorded per run

Every check's pass / fail and value; the development and validation verdicts; PBO (CSCV, 10 blocks, the gate's own);
each grid variant's average net R (so "every variant positive" is checked, not assumed); the base trades' monthly
series and Sharpe; the run's fingerprint.

## The deflated Sharpe ratio

Bailey and Lopez de Prado (2014), `india_quant.research.stats.deflated_sharpe`, on the base rules' monthly series:
the probability that the true Sharpe exceeds what the best of N skill-less trials would show.
- **V**, the variance of trial Sharpe ratios, is fixed now from the real record: the monthly Sharpe (same definition)
  of every strategy version's first development or reference run with a saved trades file, 43 versions:
  **V = 0.07101** (monthly units).
- **N** is reported three ways, because the formula assumes independent trials and ours are not (grid variants of
  one rule are highly correlated):
  - **N = 265**, every trial counted (`research/TRIALS.md`);
  - **N = 44**, strategy versions;
  - **N = 35**, strategy families.

## Candidate gate stacks (fixed now), evaluated on the recorded check outcomes

| stack | rule |
| --- | --- |
| S0 | v21 as it is (every development and validation check) |
| S1 | S0 without the PBO check (PBO reported, not a gate) |
| S2 | S1 + deflated Sharpe probability >= 0.95 at N = 265 |
| S3 | S1 + deflated Sharpe probability >= 0.95 at N = 44 |
| S4 | S1 + deflated Sharpe probability >= 0.95 at N = 35 |
| S5 | S0 + deflated Sharpe probability >= 0.95 at N = 44 |

## The rule that proposes v22 (fixed now)

1. A stack **qualifies** when its pass rate is **<= 5 %** at Sharpe 0 **and** on both `syn_random` cases, and
   **>= 60 %** at Sharpe 1.0.
2. Among qualifying stacks, propose the one with the **lowest false-positive rate** (the worst of the three noise
   cases); ties go to the higher pass rate at Sharpe 0.8, then to the larger N.
3. If no stack qualifies, **propose nothing**: v21 stays, and the report says which requirement failed and by how much.
4. Walk-forward and the holdout are kept in every stack. `reference_only` strategies may return only as a **new
   version** under v22; no recorded verdict moves.

## Reported without a pass mark

Pass rates at Sharpe 0.5 and 1.5; which check decides at each level; PBO's distribution at each level, and the share of
runs whose nine variants were all positive.

## What this study cannot say

Synthetic markets have one kind of edge (an event drift) and no regime changes; the real strategies' edges are of other
kinds. The calibration says how the gates behave on a known truth, not what any real strategy is worth.
