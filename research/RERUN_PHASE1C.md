# Phase 1c re-run: every published backtest, on the shared core

Run 2026-11-02 with `research/rerun.py --asof 2026-11-01` (the data cached on
the day the results were first published). Raw outputs:
`baseline_1c.json` (old costs), `after_yahoo_1c.json`, `after_nse_1c.json`
(kept outside the repository with the data).

## 1. Same Yahoo data, costs moved to the dated core schedule

Exit criterion: identical results except the documented cost change. **Met.**

| result | before | after |
| --- | --- | --- |
| ORB intraday: trades, avg R net | 180, -0.364 | 180, -0.364 |
| ORB intraday: costs | ₹13,161.93 | ₹13,193.19 (+₹31.26: NSE charge ₹307 vs ₹297 per crore, plus GST) |
| ORB intraday: net P&L | -₹18,973 | -₹19,004 |
| Daily setups (5-day swing) | all six rows | unchanged to 3 decimals |
| Go-live verdicts (oversold, rsi2_trend, momentum_12_1, high52_trend) | all FAIL | all FAIL; averages change in the 5th decimal |

## 2. NSE official data instead of Yahoo (same rules, same costs)

NSE end-of-day bhavcopies, split/bonus-adjusted with confirmed events,
renamed companies stitched, trades touching an unconfirmed jump removed.
Market filter (`^NSEI`) still from Yahoo.

Daily setups, 5-day swing (avg R after costs, trades):

| setup | Yahoo | NSE |
| --- | --- | --- |
| breakout_20d | -0.122 (3,094) | -0.122 (3,079) |
| bull_flag | -0.053 (663) | -0.050 (666) |
| reclaim_ma20 | -0.067 (2,705) | -0.069 (2,693) |
| oversold | -0.016 (739) | +0.001 (727) |
| oversold_bounce | -0.114 (675) | -0.106 (664) |
| baseline | -0.080 (10,839) | -0.081 (10,772) |

Go-live test (avg R after costs: Nifty 50 / Nifty Next 50 / last 12 months):

| strategy | Yahoo | NSE | verdict |
| --- | --- | --- | --- |
| momentum_12_1 | +0.144 / +0.071 / -0.264 | +0.134 / +0.059 / -0.273 | FAIL / FAIL |
| high52_trend | -0.015 / +0.216 / -0.231 | -0.025 / +0.221 / -0.232 | FAIL / FAIL |
| rsi2_trend | -0.014 / +0.020 / -0.016 | -0.012 / +0.016 / -0.005 | FAIL / FAIL |
| oversold | -0.016 / +0.035 / -0.102 | +0.001 / +0.014 / -0.106 | FAIL / FAIL |

## Conclusions

1. Moving to the core changed costs exactly as documented and nothing else.
2. Official exchange data confirms every published conclusion: no strategy
   passes, and no number moves by more than about 0.02R between sources. The
   earlier Yahoo-based findings were not artefacts of Yahoo's data.
3. Momentum is slightly weaker on NSE data; oversold looks slightly better on
   the Nifty 50 and worse on the Next 50. Neither change is meaningful against
   the failed checks.
4. These comparisons were planned before running them and are not used to
   pick a strategy: nothing here is tuned.
