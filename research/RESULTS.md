# Results of the pre-registered candidates

Run 2026-11-01, once each, with the settings in `PREREGISTRATION.md` and the
unchanged go-live test (`backtest.py validate --setup <name>`). Daily bars to
2026-10-30; the 200-day and 252-day look-backs mean trades start in 2022.
Average R is after all delivery costs and slippage.

## Verdict: none passes

| check | rsi2_trend | momentum_12_1 | high52_trend |
| --- | --- | --- | --- |
| trades (300+) | 2,439 ✓ | 626 ✓ | 935 ✓ |
| avg R, Nifty 50 (> 0) | -0.014 ✗ | +0.144 ✓ | -0.015 ✗ |
| avg R, Nifty Next 50 (> 0) | +0.020 ✓ | +0.071 ✓ | +0.216 ✓ |
| beats baseline, Nifty 50 | ✓ | ✓ | ✓ |
| beats baseline, Nifty Next 50 | ✓ | ✗ | ✓ |
| 90 % range clears 0 | -0.015 ✗ | +0.030 ✓ | +0.017 ✓ |
| last 12 months (> 0) | -0.016 ✗ | -0.264 ✗ | -0.231 ✗ |
| **result** | **FAIL** | **FAIL** | **FAIL** |

Year by year (trades, average R after costs):

| | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- |
| rsi2_trend, Nifty 50 | 157 -0.04 | 339 -0.03 | 487 +0.00 | 295 +0.02 | 46 -0.24 |
| rsi2_trend, Next 50 | 124 -0.04 | 318 +0.07 | 427 +0.02 | 206 -0.00 | 40 -0.02 |
| momentum_12_1, Nifty 50 | 10 -0.76 | 110 +0.39 | 119 +0.09 | 80 +0.09 | 10 -0.58 |
| momentum_12_1, Next 50 | 10 -0.50 | 110 +0.44 | 107 -0.21 | 61 +0.14 | 9 -0.86 |
| high52_trend, Nifty 50 | 13 -0.55 | 175 +0.33 | 202 -0.16 | 86 -0.20 | 32 -0.30 |
| high52_trend, Next 50 | 19 +0.57 | 151 +0.55 | 183 +0.03 | 49 +0.07 | 25 -0.42 |

## What it means

- **momentum_12_1 is the strongest candidate.** It made money after costs on
  both groups of stocks, and the combined average is clear of zero. It fails
  because the last 12 months lost money (-0.26R over 57 trades) and it did
  not beat simply holding every uptrending Next 50 stock. Its gains came
  mostly from 2023, a strong year for Indian momentum.
- **high52_trend** worked well on the Next 50 and not on the Nifty 50, and
  lost recently: a rule that only works on one group is not dependable.
- **rsi2_trend** is close to zero everywhere: after costs there is nothing
  left of the pullback effect in these stocks.
- 2026 hurt every long-only rule; the market filter kept them out of much of
  it, and the few trades taken lost.
- Today's index lists make every number here look better than it was.

## What happens next (decided now, before more data)

1. Nothing goes live. The go-live gate stays as it is.
2. `momentum_12_1` was meant to be tracked forward in dry run; no such tracking
   ran until 2026-11-10 (corrected then). It is now forward-tracked from
   2026-11-02 by `python -m india_quant.live daily`, as evidence only.
3. The validate test is re-run monthly. If momentum_12_1 ever passes, it
   still needs 20 dry-run sessions before trader-risk allows live money.
4. No new variants of these three are tried on the same five years.
