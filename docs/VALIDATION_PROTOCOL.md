# Validation protocol (Phase 3)

Written and committed on 2026-11-02, **before** any of the eight new strategies
was run. The machine-readable copy is `config/research/protocol.json`. Its
sha256 is locked in `research/protocol_lock.json`, and the engine
(`india_quant/research`) refuses to run under a different protocol. A rule
change needs a new protocol version and a new lock, with the reason written
here. The git history shows whether the rules came before the results.

```
python -m india_quant.research fetch --root ../qdata        # Nifty 500 labels + Nifty 50 history
python -m india_quant.research pipeline --root ../qdata     # development + validation, never the holdout
python -m india_quant.research holdout ID --root ../qdata   # the one look, deliberate and per strategy
python -m india_quant.research leaderboard
python -m india_quant.research verify                       # experiment registry hash chain
```

## Periods

| period | signals | bars read | purpose |
| --- | --- | --- | --- |
| warm-up | none | 2016-01-01 onward | indicators (200-day, 252-day) and the universe |
| development | 2020-07-01 to 2025-10-31 | up to 2025-10-31 only | every test below |
| holdout | 2025-11-01 to 2026-10-30 | up to 2026-10-30 | one run per strategy version, after validation |
| forward paper | from 2026-11-02 | live | Phase 9, the only truly unseen data |

- **The holdout cut is built into the loader.** A development dataset holds no
  bar dated after 2025-10-31, so a development run cannot see the holdout even
  by mistake.
- **Development starts at 2020-07-01 because of costs.** `india_quant.costs`
  has sourced rules from that date. Before July 2020, stamp duty was set state
  by state, and the SEBI and NSE fee history could not be confirmed from
  primary sources. The cost engine refuses to guess, so it is not asked to.
- **The holdout is not pristine market-wise.** The nine strategies ported in
  Phase 2 were tested on data that includes these 12 months, so the period's
  general behaviour has been seen. It is pristine strategy-wise: none of the
  eight new strategies has ever been run on it, and none of their rules was
  tuned to it. Forward paper trading is the clean test.

## Universe: liquid200 (point in time)

- **Membership.** On the first session of each month, take the 200 EQ stocks
  with the highest median traded value (unadjusted close × volume) over the
  previous 63 sessions. Each needs at least 63 sessions of history, a trade in
  the 5 sessions before the month starts, and an unadjusted close of at least
  ₹50. Membership holds for the month, and only members can signal.
- **No survivorship from today's lists.** The universe is built from every NSE
  EQ row, so stocks that later fell, were suspended or were delisted are in
  it while they traded.
- **Stocks whose data stops.** When a stock's data stops before the period
  ends, its open position is closed at the last close and counted (flagged
  `data_ended`), not dropped.
- **Unconfirmed price jumps.** A trade is dropped if an unconfirmed jump
  (a possible unadjusted split) lies between 63 sessions before its signal and
  its exit.

## Execution

Execution is the Phase 2 engine, unchanged:

- entry at the next open, plus 3 bps slippage per fill;
- a gap through the stop fills at the open;
- when stop and target are touched in the same bar, the stop counts;
- prices are rounded to NSE's tick grid;
- dated Zerodha/NSE costs;
- sizing: ₹1,000 maximum loss per trade, positions capped at 75 % of ₹1,00,000.

## Stages and gates

Thresholds are fixed in advance. Every stage is recorded, and a failed stage
is final for that version.

**1. Development** (base rules, base costs). Pass → BACKTESTED, fail → REJECTED.
- at least 200 trades (100 for monthly cross-sectional strategies);
- average net R > 0;
- net profit factor ≥ 1.10.

**2. Validation.** Every check must hold. Pass → VALIDATION, fail → REJECTED.

| check | rule |
| --- | --- |
| block bootstrap | 5th percentile of mean net R > 0 (5,000 resamples of exit-months, seed 20261102) |
| stressed costs | average net R > 0 with costs ×2 |
| stressed slippage | average net R > 0 at 10 bps per fill (20 bps reported) |
| walk-forward | anchored, yearly folds 2021–2025: the grid variant best in the train window is used on the next year; the joined out-of-sample average net R > 0 |
| stability | the frozen base rules are positive in at least 3 of the 5 years |
| sensitivity | at least 70 % of the pre-registered grid (3 × 3 around the base) has average net R > 0 |
| overfitting | PBO by CSCV (10 time blocks, 252 splits) ≤ 0.30. **From v22: a gate only for versions registered on or before 2026-11-18; later versions report it** (see below) |
| breadth | average net R > 0 in both universe halves (rank 1–100, 101–200 on the signal date) |
| concentration | average net R > 0 without the 5 best stocks |

**3. Holdout.** Run once, only from VALIDATION, and only from a committed
tree. Its opening is recorded before the result is computed, so it cannot be
retried. Pass → PAPER_APPROVED (paper trading only), fail → REJECTED.
- at least 30 trades (20 for cross-sectional strategies);
- average net R > 0;
- average net R > 0 with costs ×1.5.

## Grids (pre-registered, the only variants ever run)

| strategy | parameter 1 | parameter 2 |
| --- | --- | --- |
| trend_pullback | rsi_level 35 / **40** / 45 | atr_stop 1.5 / **2.0** / 2.5 |
| rvol_breakout | rvol_min 1.5 / **2.0** / 2.5 | lookback 10 / **20** / 40 |
| volatility_expansion | nr 4 / **7** / 10 | target_r 1.5 / **2.0** / 3.0 |
| rs_momentum | lookback 42 / **63** / 126 | top 5 / **10** / 15 |
| sector_momentum | lookback 42 / **63** / 126 | top_industries 1 / **2** / 3 |

## Not testable, and reference runs

- **Intraday strategies** (vwap_reclaim, intraday_mean_reversion, gap_and_go,
  orb_15m) cannot be tested in development. The only free 5-minute history
  (Yahoo, about 60 sessions) lies entirely inside the holdout. They are
  recorded as `not_testable` and stay RESEARCH until intraday history exists,
  from a vendor or collected forward.
- **sector_momentum** uses today's Nifty 500 industry labels, a
  classification look-ahead. Stocks outside the Nifty 500 have no label.
- **The eight daily strategies rejected earlier** get one reference run each,
  for the leaderboard. Their status does not change, and their holdout is
  spent.

## Protocol versions

| version | date | change |
| --- | --- | --- |
| 1 | 2026-11-02 | first version (never used for a run) |
| 2 | 2026-11-02, before any run | a stock must have traded in the 5 sessions before the month start to be eligible. Version 1 let a delisted stock keep its place on stale volume; the loader test found it |
| 3 | 2026-11-03, before any futures run | adds the index-futures section (`docs/FUTURES.md`); cash sections unchanged |
| 4 | 2026-11-04, before any futures run | futures instruments cut to NIFTY and BANKNIFTY on liquidity alone; a contract is its calendar month; roll at the latest session both months traded; gates and grids unchanged |
| 5 | 2026-11-05, before any options run | adds the index-options section (`docs/OPTIONS.md`); cash and futures sections unchanged |
| 6 | 2026-11-05, before any re-run | adds the data revision rule: NSE's weekend sessions were missing because the ingest asked for weekdays only. No gate, grid, period or strategy changes |
| 7 | 2026-11-05, before any of these runs | adds nine strategies from the directive's research list that end-of-day data can test (`docs/OPTIONS.md`, `docs/FUTURES.md`) and the cash index closes for the basis. Existing gates, grids, periods and strategies unchanged |
| 8 to 18 | 2026-11-05 to 11-11 | see `config/research/protocol.json` `changes` |
| 19 | 2026-11-13, before any forward run used it | forward period only: Nifty 50 and Nifty Bank closes (market filter, relative strength, futures basis) from NSE's F&O bhavcopy underlying price (`processed/index_eod.parquet`) instead of Yahoo, which lags NSE and leaves out special sessions. Identical to the paisa on the 581 / 580 shared sessions. Development and holdout keep the Yahoo history; no result, gate, grid, period, cost or strategy rule changes |
| 20 to 21 | 2026-11-16 | see `config/research/protocol.json` `changes` |
| 23 | 2026-11-19, before any run of them | validation grids for momentum v2's four families, the 12 variants its frozen pre-registration names; nothing else changes |
| 22 | 2026-11-18, adopted by the user after B8, before any run under it | PBO reported, not a gate, for versions registered after 2026-11-18 (see "Why v22") |

### Why v22 (18 Nov 2026)

Fix plan B8 measured the gates themselves (`research/GATE_CALIBRATION.md`, preregistered in
`research/tester_validation/PREREGISTRATION_10_gate_calibration.md`): 1,200 synthetic markets with a planted edge of
known size, judged by the real v21 code.

- v21 passed none of the 400 noise runs, but only 47.5 % of the planted Sharpe-1.0 edges and 34.5 % at 0.8. PBO was
  the check that failed them most often (78 of 200 at Sharpe 1.0).
- Without the PBO gate (stack S1), noise still passed 0 % and Sharpe 1.0 passed 67 %. The preregistered rule (false
  passes ≤ 5 %, pass rate at Sharpe 1.0 ≥ 60 %) chose S1, and the user adopted it.
- **Caveat, recorded before any use:** the runs labelled Sharpe 1.0 measured 1.23 on average. At a measured Sharpe of
  about 1.0 (the runs labelled 0.8) S1 passes 49 %. v22 still misses about half of genuine Sharpe-1.0 edges.
- The deflated Sharpe ratio is reported, never a gate: at the spread of Sharpes across our real trials it rejected
  every planted edge, even Sharpe 1.5.
- PBO is still computed and reported for every run. On grids of genuinely positive variants its median was 0.21 at
  Sharpe 1.0, not the 0.5 the audit suggested, but it is noisy enough to reject a third of real edges.
- **No recorded verdict moves:** a version registered on or before 2026-11-18 keeps PBO as a gate, even if re-run. A
  reference-only or rejected strategy returns only as a new version.

## Records

- **Experiment registry.** Every run appends a hash-chained record to
  `research/experiments.jsonl`. A record holds the git commit, the strategy
  fingerprint, the protocol sha256, the data manifest (the dataset's sha256),
  the checks, the metrics, and the trades file with its sha256.
- **Reports.** A report per stage goes to `research/reports/`.
- **Status.** The lifecycle status is kept in `research/strategy_status.json`,
  and the leaderboard in `research/LEADERBOARD.md`.
