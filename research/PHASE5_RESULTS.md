# Phase 5 results (2026-11-05)

> These figures are from before 10 missing weekend sessions were added. Re-running changed no
> verdict: see `DATA_REVISION_RESULTS.md`.

These results come from protocol v5 (`docs/OPTIONS.md`). The rules were
committed before any options run (commit `d27a3d7`).

- **Data:** NSE F&O bhavcopies, real NIFTY and BANKNIFTY option contracts,
  end-of-day.
- **Development period:** 2020-07-01 to 2025-10-31.
- **Records:** experiments E00026 to E00030 in `research/experiments.jsonl`
  (hash chain intact); per-stage reports in `research/reports/`.

## Outcome

**No options strategy passed validation, so no holdout was used.** All four are
REJECTED, each by a check written down before it ran.

| strategy | trades | win rate | avg net R | profit factor | stage reached | why it was rejected |
| --- | --- | --- | --- | --- | --- | --- |
| opt_bull_put_spread | 103 | 90 % | +0.051 | 2.48 | validation | PBO 0.41 (limit 0.30). Every other check passed |
| opt_straddle_low_iv | 55 | 42 % | −0.032 | 0.83 | development | Loses after costs; under the 100-trade minimum |
| opt_monthly_condor | 128 | 72 % | −0.051 | 0.74 | development | Loses after costs |
| opt_weekly_condor | 518 | 54 % | −0.081 | 0.62 | development | Loses after costs |

R is the structure's largest possible loss. "+0.051 R" means the average trade
made 5.1 % of what it could have lost, after costs.

Intraday option strategies were not attempted: they are **NOT TESTABLE** on free
data.

## What the results say

### opt_bull_put_spread came closest, and is still rejected

It passed eight of the nine validation checks:

- bootstrap lower bound +0.025 R;
- doubled costs (+0.039 R) and 2 % slippage (+0.042 R);
- walk-forward out of sample (+0.044 R);
- 4 of 5 positive years;
- all 9 grid variants positive;
- NIFTY (+0.053 R) and BANKNIFTY (+0.048 R) separately;
- without its 5 best trades (+0.042 R).

It failed the overfitting check: PBO 0.41 against a limit of 0.30. All nine
variants are positive, so this speaks to choosing between them more than to
whether any effect exists. **The limit was set in advance and it is not being
moved because the result came close.**

Three things would make it a weak case even if it had passed:

- **No crash in the sample.** The period starts after March 2020, and the rule
  only sells puts above the 200-day average. A strategy that wins small 90 % of
  the time looks exactly like this until the period when it does not. This limit
  was written down before any result.
- **The return is small.** About +0.05 R a trade over 19 trades a year across
  both indices is roughly 1 R a year, where R is one structure's largest loss.
- **It is a bet on a rising market.** Sold puts earn more when the market rises,
  and the market rose. No market-exposure baseline was part of the gates.

### The short-volatility premium did not survive costs here

The monthly condor loses before costs too (−0.024 R gross, after modelled
slippage), and so does the weekly (−0.024 R gross, −0.081 R net). One possible
explanation is that the call side lost what the put side earned, in a period
when Indian indices mostly rose. The two sides were not measured separately, and
the put spread also has a trend filter the condors lack, so this is not
established. On the weekly condor, costs alone take 0.05 R on a typical trade,
so frequent four-leg trading is expensive before anything else is considered.

This is a test of these structures with this slippage model, on one five-year
period. It does not show that no volatility premium exists in Indian options.

### opt_straddle_low_iv

Its 55 trades are too few for the 100-trade minimum, and it also lost money, so
the count did not decide the outcome.

## Audit

The bull put spread looked too clean (profit factor 2.48, drawdown 1.06 R), so
it was checked before being reported:

- **Opening prices.** The first-day change from open to close is worth about
  +0.004 R a trade on average, against the +0.051 R result. Opening fills are not
  creating it.
- **By hand.** Trades recomputed from the raw quotes match the engine. In the
  worst trade (BANKNIFTY, February 2021) the credit is 563.7 × 0.99 − 306.7 × 1.01
  = 248.3 and the largest loss is 1,000 − 248.3 = 751.7, both as recorded.
- **Reproducible.** Replaying the rule reproduces the 103 trades and +0.0509 R.
- **Fills.** Each trade had every leg priced at the exit (no stale legs on the
  three credit structures). 8 entry attempts on the bull put spread, 13 on the
  monthly condor and 4 on the weekly condor found a leg with no open, and retried
  on the next session in the window where one was left.

**A gap found in the audit, now fixed:** the saved trade files for these runs do
not list the legs, so a leg-level check needed a replay of the rule. Later runs
save the expiry, strikes and stale-leg count.

## Limits

- **Modelled spreads.** No bid/ask history exists, so slippage (1 % of premium,
  2 % in stress) is an assumption, not a measurement. Opens are the weakest prices
  in the file.
- **Two correlated indices.** Monthly trades on NIFTY and BANKNIFTY are close to
  one bet a month, so the statistics are weaker than the trade counts suggest.
- **Not modelled.** Margin, tax, and peak-margin rules.
- **R is not rupees.** One lot of these structures still carries a loss of
  thousands of rupees or more: the worst trade above risked about 750 points on a
  lot of 14 (roughly ₹10,500). That does not fit a ₹3,000 account.

## Where this leaves the project

Across Phases 3, 4 and 5, **none of the 21 testable daily strategies qualifies
for paper trading**, and no holdout has been used. The three intraday strategies
still lack data, and orb_15m was rejected earlier. Live trading remains disabled
in code. Next on the roadmap is Phase 6: the paper broker and portfolio risk
engine, which does not depend on any strategy having passed.
