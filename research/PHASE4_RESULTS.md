# Phase 4 results (2026-11-05)

> These figures are from before 10 missing weekend sessions were added. Re-running changed no
> verdict: see `DATA_REVISION_RESULTS.md`.

These results come from protocol v4 (`docs/FUTURES.md`). The rules were
committed before any futures run (commits `fe45b74` and `51fbb9f`).

- **Data:** NSE F&O bhavcopies, NIFTY and BANKNIFTY monthly futures, rolled 3
  weekdays before expiry.
- **Development period:** 2020-07-01 to 2025-10-31.
- **Records:** experiments E00021 to E00025 in `research/experiments.jsonl`
  (hash chain intact); per-stage reports in `research/reports/`.

## Outcome

**No futures strategy passed validation, so no holdout was used.** All four
are REJECTED, each by a check written down before it ran.

| strategy | trades | avg net R | profit factor | stage reached | why it was rejected |
| --- | --- | --- | --- | --- | --- |
| fut_turn_of_month | 114 | +0.157 | 1.54 | validation | Bootstrap lower bound −0.014 (needs > 0); PBO 0.58 (needs ≤ 0.30) |
| fut_rsi2 | 135 | −0.049 | 0.83 | development | Loses after costs |
| fut_donchian | 67 | −0.224 | 0.65 | development | Loses after costs; also under the 100-trade minimum |
| fut_tsmom | 126 | −0.350 | 0.43 | development | Loses after costs |

R is the loss at the stop. "+0.157 R" means the average trade made 15.7 % of
what it risked, after costs.

## What the results say

### fut_turn_of_month came closest

It passed seven of the nine validation checks:

- doubled costs (+0.145 R) and 5 bps slippage (+0.126 R);
- walk-forward out of sample (+0.093 R);
- 3 of 5 positive years;
- all 9 parameter variants positive;
- NIFTY (+0.144 R) and BANKNIFTY (+0.169 R) separately;
- without its 5 best trades (+0.068 R).

It failed on two:

- **Bootstrap.** The plausible range for the average runs from −0.014 R to
  +0.333 R, so zero cannot be ruled out at the pre-registered level. About
  6.7 % of resamples came out at or below zero.
- **PBO 0.58.** Picking the best variant in sample does not carry out of
  sample. All nine variants are positive, so this speaks to choosing between
  them rather than to whether the effect exists, but the rule is the rule.

**The effect is also fading:** +0.17 R in 2021, +0.40 in 2022 and +0.38 in
2023, then −0.09 in 2024 and −0.18 in 2025. It is long-only in a rising
market, so part of it is simply market exposure. No market-exposure baseline
was part of the gates.

It is rejected. Any return would need a new version with rules written first,
and new data to judge it on.

### fut_tsmom: audited, and the loss is real

A loss this large for a mostly long strategy (73–79 % of trades) in a rising
market was checked against the raw bars:

- trades recomputed by hand match the engine;
- costs are small (0.012 R a trade);
- 69 of the 126 trades hit the 3 × ATR stop inside the month.

Surviving longs average about +0.5 R, which does not pay for that many −1 R
stops. **This judges the version with a stop.** The stop is this repository's
rule that every trade has one. The original paper (Moskowitz, Ooi and Pedersen,
2012) has no such stop and sizes by volatility, and that version was not
tested. The result does not refute the paper. Because the base rules failed
development, the wider stops in the grid (2 and 4 × ATR) were not run either.

### fut_donchian

Its 67 trades are too few for the 100-trade minimum, which was kept when the
universe shrank to two instruments. It also lost money, so the count did not
decide the outcome.

## Data findings (before any run)

These were found while building the series, and fixed before any strategy
ran (protocol v4):

- **Liquidity.** NIFTY and BANKNIFTY trade about 139,000 near-month contracts
  a day. FINNIFTY trades 526, and MIDCPNIFTY had 158 no-trade days and some
  months that never traded on the same day as the next. Both were dropped on
  liquidity alone, because 2 bps slippage would be fiction there.
- **Re-dated contracts.** NSE moves the expiry of live contracts (BANKNIFTY
  January 2025; the September 2025 move to Tuesdays). These are the same
  contracts and are no longer treated as rolls.
- **Weekly futures.** FINNIFTY and MIDCPNIFTY list weekly futures, which are
  not the monthly contract.
- **More history.** 610 more F&O days (2019-07 to 2021-10) were added. One
  download timed out and succeeded on retry. The series has 76 rolls in 76
  months on each instrument, all on schedule, with roll gaps from −0.17 % to
  +0.89 %.

## Limits

- **Two correlated instruments and about 5 years.** The statistics are weak,
  and a real small effect could fail these gates.
- **Sizing.** Results are in R per lot. One NIFTY lot is worth about ₹15 lakh
  and needs roughly ₹1.5–2 lakh of margin, so these contracts do not fit a
  small account whatever the result.
- **Not modelled.** Margin calls, peak-margin rules and bid/ask history.

## Where this leaves the project

Across Phases 3 and 4, **none of the 17 testable daily strategies qualifies for
paper trading**, and no holdout has been used. Live trading remains disabled in
code. Phase 5 (options on real contracts, end-of-day data only) is next on the
roadmap.
