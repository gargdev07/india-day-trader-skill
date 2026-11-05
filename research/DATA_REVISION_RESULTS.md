# Data revision: weekend sessions (2026-11-05)

**No verdict changed.** Every strategy tested in Phases 3 to 5 was re-run with the
same rules and gates on the corrected data, and each one that failed before still
fails. All statuses are unchanged, and no holdout was run.

## What was wrong

The ingest and build asked NSE for weekdays only, but NSE sometimes trades at
weekends. The Phase 1b report's "0 anomalies" could not see this, because it only
looked at weekdays.

| | checked | sessions found |
| --- | --- | --- |
| cash, 2016-01 to 2026-10 | 1,130 weekend days | 10 |
| F&O, 2019-07 to 2026-10 | 764 weekend days | 9 |

The ten sessions are:

- 2016-10-30, 2019-10-27 and 2020-02-01: before development signals start, so they
  feed indicators only;
- 2020-11-14, 2023-11-12, 2024-01-20, 2024-03-02, 2024-05-18 and 2025-02-01 (the
  Budget): inside the development period;
- 2026-02-01: inside the holdout, added to the data and read by no run.

The F&O list is the same without 2016-10-30, which is before the F&O data starts.

The ingest now asks about every day and NSE's answer decides; the completeness
report checks weekends and lists the sessions it finds.

## Results

Protocol v6 set the method before any re-run (commit `b1a4e1c`). A revision is
recorded under its own kind beside the original, and it never moves a status.
Records E00031 to E00056 are in `research/experiments.jsonl`, and the chain verifies.

**The five strategies that reached validation:**

| strategy | avg net R: was → now | trades: was → now | validation | checks failed now |
| --- | --- | --- | --- | --- |
| fut_turn_of_month | +0.1565 → +0.1565 | 114 → 114 | FAIL → FAIL | bootstrap, PBO |
| trend_pullback | +0.1408 → +0.1309 | 314 → 313 | FAIL → FAIL | PBO |
| rs_momentum | +0.1084 → +0.1135 | 491 → 490 | FAIL → FAIL | positive years, **and now PBO** |
| sector_momentum | +0.0867 → +0.0850 | 266 → 265 | FAIL → FAIL | bootstrap, breadth, concentration (**no longer PBO**) |
| opt_bull_put_spread | +0.0509 → +0.0510 | 103 → 103 | FAIL → FAIL | PBO |

**The other sixteen:**

| strategy | avg net R: was → now | trades: was → now | development |
| --- | --- | --- | --- |
| momentum_12_1 (reference) | +0.1572 → +0.1525 | 499 → 498 | PASS → PASS |
| high52_trend (reference) | +0.1128 → +0.1118 | 2,873 → 2,886 | PASS → PASS |
| oversold (reference) | +0.0643 → +0.0627 | 2,635 → 2,633 | PASS → PASS |
| oversold_bounce (reference) | +0.0415 → +0.0394 | 2,353 → 2,359 | PASS → PASS |
| rsi2_trend (reference) | +0.0073 → +0.0069 | 7,684 → 7,727 | FAIL → FAIL |
| rvol_breakout | −0.0248 → −0.0241 | 3,416 → 3,446 | FAIL → FAIL |
| reclaim_ma20 (reference) | −0.0333 → −0.0330 | 11,941 → 11,998 | FAIL → FAIL |
| volatility_expansion | −0.0420 → −0.0408 | 10,460 → 10,540 | FAIL → FAIL |
| bull_flag (reference) | −0.0576 → −0.0550 | 5,031 → 5,045 | FAIL → FAIL |
| breakout_20d (reference) | −0.0572 → −0.0577 | 13,734 → 13,813 | FAIL → FAIL |
| opt_monthly_condor | −0.0506 → −0.0478 | 128 → 128 | FAIL → FAIL |
| opt_straddle_low_iv | −0.0324 → −0.0358 | 55 → 55 | FAIL → FAIL |
| opt_weekly_condor | −0.0805 → −0.0805 | 518 → 518 | FAIL → FAIL |
| fut_rsi2 | −0.0487 → −0.0355 | 135 → 137 | FAIL → FAIL |
| fut_donchian | −0.2243 → −0.2258 | 67 → 67 | FAIL → FAIL |
| fut_tsmom | −0.3504 → −0.3391 | 126 → 126 | FAIL → FAIL |

Reference strategies are re-run through development only, as they were originally.

## How to read it

- **The re-runs did use the new data.** Fingerprints differ from the originals, and
  trades changed. fut_turn_of_month's matching average is a coincidence: 12 of its
  trades moved, and its total went from 17.843 R to 17.841 R. opt_weekly_condor's 518
  trades are identical: it exits by date, not by counting sessions, and no weekend
  session fell on a day it acted.
- **The PBO swings are a warning, not a finding.** Six extra sessions out of about 1,300
  moved rs_momentum's PBO from 0.22 to 0.48, sector_momentum's from 0.40 to 0.21 and
  trend_pullback's from 0.69 to 0.85, against a limit of 0.30. Swings that large from a
  handful of days show that this check is unstable on these samples, so a single PBO
  reading should not carry much weight. Neither pass/fail flip changes a verdict, because
  each of those two strategies fails other checks as well.
- **The closest strategy is unchanged.** opt_bull_put_spread still fails only PBO.
- **Same code apart from the data.** Between the originals and these runs, the only
  engine changes add reporting fields (`turnover_inr`, a performance block). All
  existing strategy fingerprints and grids are unchanged. These records carry protocol
  v7's hash, whose rules for these strategies match v6.

## Still not complete

- **NSE has no F&O file for 2021-03-30.** Cash published that day, and F&O answers 404
  in both file formats, so the futures and options series skip one real session in the
  development period. This is the single anomaly in the completeness report.
- **The Nifty index history from Yahoo holds only one of the weekend sessions**
  (2025-02-01). On the others, the market filter has no reading, so strategies using it
  do not signal. That leaves out possible signals rather than inventing any.
- **The paper broker treats weekends as closed**, so it would refuse orders in a real
  weekend session. This does not affect research, and it is on the side of caution.
