# INDIA QUANT completion report (research batches 3 to 5)

**Update after the git commit was authorised (batches 4 and 5).**

* **opt_bull_put_spread v2 holdout (E00327).** Profitable on unseen data: +0.052 R, 7 of 8 winners. But it had 8 trades against the pre-registered minimum of 15, so it is REJECTED.
* **high52_trend v2 (E00329).** Fails validation: positive in only 2 of 5 years.
* **momentum_12_1.**
  * v2 (E00331) failed because no PBO grid existed.
  * Protocol v21 registered the grid first.
  * v3 (E00333) then measured **PBO 0.92**, so it is REJECTED.
* **Final count:** 35 REJECTED, 3 NOT TESTABLE, 0 candidates, 0 approved.
* **Where the work is.** Committed and pushed to `origin/main`. Why each strategy failed: `WHY_STRATEGIES_FAILED.md`.

The sections below are batch 3 as written then; where they disagree, the update above is current.

Status at 16 Nov 2026, early morning IST. Everything is local and uncommitted.

**Correction to the previous version of this report.** It said the cause of the engine-prefix discrepancies was "not established". That was wrong. The repository already recorded the cause: engine defects fixed in engine v2 and v3, with regression tests in `tests/test_engine_repair.py`. See section 3B.

## Reproducible master command

```bash
python research/run_all.py
```

It runs, in order:

1. Verifies the registry hash chain and the strategy lock.
2. Re-runs every recorded baseline from its rules on the current data, without writing to the registry, and compares the trades.
3. Runs the news-aware experiments.
4. Writes every report.

Options:

* `--skip-reproduce` reports only.
* `--gdelt` rebuilds the news archive first.

The protocol stages, which move statuses and append records, are run one at a time:

```bash
python -m india_quant.research develop ID --root ../qdata
```

```bash
python -m india_quant.research validate ID --root ../qdata
```

```bash
python -m india_quant.research revise --root ../qdata
```

## 1. All 38 strategies: backtested, reproduced, reported

| deliverable | where |
| --- | --- |
| master report, one row per strategy version (44 versions, 38 strategies) | `STRATEGY_RESEARCH_MASTER_REPORT.md`, `STRATEGY_BACKTEST_RESULTS.csv` |
| individual strategy reports (44) | `strategies/<id>_v<version>.md` |
| historical data coverage | `HISTORICAL_DATA_COVERAGE.md` |
| news archive and provenance | `NEWS_ARCHIVE_PROVENANCE.md` |
| baseline vs news-aware comparison | `../NEWS_BACKTEST_COMPARISON.md` |
| unresolved issues | section 6 below, and `STRATEGY_RESEARCH_GAPS.md` |
| 5-minute data sources, with costs | `INTRADAY_DATA_SOURCES.md` |

**Final verdicts (latest version of each strategy, frozen protocol, no overrides):**

| verdict | count | strategies |
| --- | --- | --- |
| APPROVED_FOR_FURTHER_PAPER_VALIDATION | 0 | |
| RESEARCH_CANDIDATE | 0 | |
| REJECTED | 35 | each with its decisive experiment and failed checks in its individual report; causes in `WHY_STRATEGIES_FAILED.md` |
| NOT_TESTABLE_INSUFFICIENT_DATA | 3 | gap_and_go, intraday_mean_reversion, vwap_reclaim |

**Independent verification.**

* **Reproduction.** Every one of the 37 recorded development baselines was re-run from its rules on the current data, with no registry write, and its trades compared with the recorded trade file. **All 37 are identical trade for trade** (`research/batch3/reproduction.json`).
* **Recomputed metrics.** The master report recomputes every metric from the sha256-checked trade files. The recomputed trade counts, expectancy and profit factor agree with the registry.

**Native data per family.**

| family | data |
| --- | --- |
| cash | daily NSE CM bhavcopy |
| futures | daily NSE F&O index futures |
| options | daily NSE F&O index options, with real strikes, expiries and per-leg fills |
| intraday | none |

No daily bars were substituted for intraday, and no synthetic data was presented as a result. Coverage is 2020-07-01 to 2025-10-31 for every testable strategy (`HISTORICAL_DATA_COVERAGE.md`).

## 2. The three NOT TESTABLE strategies

* **No legitimate free source covers 2020 to 2025 at 5 minutes** (`INTRADAY_DATA_SOURCES.md`).
* **Recommendation (needs your approval):** one month of **Zerodha Kite Connect, about Rs 500**. Its equity minute history goes back more than 5 years. It needs a Zerodha account, a login on your machine, and personal use only.
* **Free but partial:** Upstox, with history from Jan 2022 only. Using it needs a protocol amendment for the shorter window.
* **Other options:** Dhan at Rs 499 + GST a month, from about Nov 2021. Kotak Neo: no historical candle endpoint was found; ask Kotak.
* **Nothing was purchased.**

## 3. Historical correctness

**A. Minimum-price look-ahead.** Five strategies are affected: breakout_20d, bull_flag, oversold, oversold_bounce, reclaim_ma20.

* **Fix.** Version 2 of each reads the as-traded close (`close_raw`, carried on every research bar as `cr`). It was pre-registered first in `research/PREREGISTRATION_BATCH3.md` (sha256 `d076fb7c...`) and locked.
* **Audit.** Every v2 look-ahead audit is clean: the price-scale flags are gone. Tests are in `tests/test_research_batch3.py`.
* **Results.**

  | strategy | v2 development | v2 validation |
  | --- | --- | --- |
  | breakout_20d | E00267, FAIL | not reached |
  | bull_flag | E00268, FAIL | not reached |
  | reclaim_ma20 | E00269, FAIL | not reached |
  | oversold | E00270, FAIL (fills only) | on the corrected universe: development PASS, validation FAIL (bootstrap, PBO) |
  | oversold_bounce | E00271, FAIL (fills only) | on the corrected universe: development PASS, validation FAIL (bootstrap, costs x2, PBO) |

* **The v1 flags remain on record**, as they must.

**B. The ten cutoff-dependent ("engine prefix") discrepancies.**

* **Root cause.** They came from the original 5 Nov audits, which ran on engine version 1. Three engine defects were repaired, pre-registered and re-run before this session:
  1. **Engine v2 (`9a30fb1`), monthly picks.** These depended on a bar existing on the next rebalance date, which is future information. This explains the momentum and sector cases at the 2024-08-26 cut.
  2. **Engine v2 (`9a30fb1`), unfinished positions.** Positions the data could not finish were discarded and retried, a further look-ahead. This explains the "missing on the full data" cases.
  3. **Engine v3 (`e539442`), option legs.** Legs that left the stored strike band could never close.
* **Proof on current code and data.** The same audit was re-run for all ten strategies: **0 violations**, out of 692 to 145,438 trades compared each (`research/batch3/engine_prefix_reaudit.json`).
* **Regression tests.**
  * `tests/test_engine_repair.py` (existing): one test per defect, plus "the engine prefix check is clean on the cases it used to flag".
  * `tests/test_look_ahead.py` (existing): a planted engine peek is caught.
  * New: "appending future data never changes a past trade" for the v2 setups.

**C. opt_bull_put_spread.**

* **v2.** Version 2, with the same rules as v1, was pre-registered with a selection-risk disclosure.
* **Results.** Fresh experiments: development E00272 PASS, validation E00273 PASS. Bootstrap lower 5 % +0.025 R, costs x2 +0.038 R, walk-forward +0.05 R, PBO 0.238. Its status is VALIDATION, which no engine can trade: only PAPER_APPROVED or PAPER_ACTIVE are allowed.
* **The holdout was not run.** The protocol runs it only from a committed git tree, and commits were not authorised. The development period had already been seen, so the holdout is the only independent test left.
* **History.** No v1 record was altered.

**D. New finding, fixed: fund units in the stock universe.**

* **Problem.** The liquid200 universe let in fund units, against its own written rule ("200 EQ stocks"). Eight traded: NIFTYBEES, BANKBEES, GOLDBETA, LIQUIDBEES, GOLDBEES, SILVERBEES, GOLD1, LIQUIDCASE. They were up to 17 % of a strategy's trades: 86 of 518 for low_volatility.
* **Fix.** Protocol v20, written and locked before any run, excludes every ISIN beginning INF (578 symbols). Every cash strategy was re-run through the revision path (E00274 onwards). No status moved.
* **Notable outcome: low_volatility@1.** Development goes from -0.059 R to +0.062 R, but it fails validation on the bootstrap lower bound (-0.048, E00293).
* **The revision path is now version-aware.** Revising `id@1` used to silently run the newest version's rules; a test now guards this.

## 4 and 5. Historical news and news-aware experiments

* **Archive.**
  * 380,754 timestamped records.
  * Source: GDELT 1.0 daily GKG, open data with attribution.
  * Filter: Indian outlets, India-located articles, exact names of NSE-listed companies.
  * Span: 1,959 of 1,979 days from 2020-06 to 2025-10. The 20 missing days are absent at GDELT's source and are listed, not filled.
  * Provenance: each source file's sha256.
  * Headlines: none are invented; GKG has none, so the URL is the identifier.
* **Availability.** A record dated D is used only from D+2 (GDELT publishes the next US morning).
* **Exchange and regulator archives could not be used legitimately:**
  * NSE and BSE: internal website APIs.
  * RBI and SEBI: their firewalls refused automated requests, and the refusals were respected.
* **Licensed options are listed with prices, not bought.** For example, NSE corporate data is about Rs 10.6 lakh a year.
* **Experiments.** 17 cash strategy versions, each run as A (baseline), B (material news filter) and six C ablations, on identical engines and data.
* **Result: no reliable improvement.** B moved expectancy by more than one standard error in **1 of 17** strategies, upward. In **16** the change was within one standard error, indistinguishable from no effect. It is reported as a neutral result.
* **Not run for index strategies.** The archive has no reliable market-wide events.

## 6. Unresolved issues

1. **No 5-minute history** for the three intraday strategies. It needs your approval to buy (Kite Connect about Rs 500 for a month) or an account (Upstox, partial coverage).
2. **opt_bull_put_spread v2 holdout** needs a committed tree. It is your decision whether to commit and allow the single holdout run.
3. **News archive limits:**
   * daily granularity, with a 2-day availability lag;
   * today's company names, so renamed or delisted companies are missed;
   * articles, not filings;
   * no market-wide RBI or SEBI events.
   * A 15-minute archive (GDELT 2.0 via BigQuery) needs your Google Cloud account, free tier 1 TB a month. Exchange filing archives need a licence.
4. **Corporate actions.** Splits and bonuses are adjusted; dividends are not. That affects total-return strategies slightly.
5. **Options fills** are modelled from end-of-day bhavcopy closes, not quotes.
6. **Shadow evaluation behaviour.** After the next restart of the daily engine (not now: process 33000 keeps its loaded code), its shadow evaluation of the five setups will use v2 (as-traded minimum price, read from the warm-up bars' `raw_c`). The shadow never trades. You should know it changes. Nothing else in the engine path changes: the fund-unit exclusion applies to the research universe the engine's registry strategies use, and none is active.
7. **The live Kotak paper session** has not run yet. It needs you at 08:50 IST, per `docs/KOTAK_LIVE_SESSION_RUNBOOK.md`.

## Constraints kept

* **Registry.** No historical experiment record was overwritten. The registry grew from 266 to 325 records, its chain is intact, and every new record is a new id.
* **No approvals.** No strategy was approved or activated.
* **Safety.** Live trading is off. No order path exists.
* **Production untouched.** The daily engine (process 33000), its ledger and the 21:30 task were not touched.
* **qdata** was read only.
* **Git.** Nothing was committed or pushed.
* **No purchases** were made.
