# Daily forward run: readiness audit (2026-11-11)

Read-only audit, then a reliability repair (section 6). Nothing was scheduled, no Windows setting was changed, no broker was touched.

**Original verdict (audit): NOT READY TO SCHEDULE. Verdict after the repair (2026-11-12): READY TO SCHEDULE**, under the conditions in section 6.

## 1. The command and its path

```
python -m india_quant.live daily --root ../qdata
```

`india_quant/live/__main__.py` → `india_quant.live.daily.daily()`:

1. **`fetch(root)`**
   - `india_quant.data.pipeline.main(["all", ...])` runs, in order:
     - ingest: NSE CM and F&O bhavcopies (`india_quant.data.nse.Fetcher`, `nsearchives.nseindia.com`) and NSE's symbol-change list;
     - build (validated parquet);
     - `process_cash` (full rebuild of `processed/cash_eq_adjusted.parquet` and the instrument and corporate-action files; split
       candidates confirmed against Yahoo);
     - `process_exit_series`;
     - `process_fo_master`;
     - report.
   - Then `research.data.fetch_reference`: NSE's Nifty 500 list, and the Yahoo Nifty 50 and Bank Nifty histories, cached once per date.
2. **`forward.track()`** for the 10 strategies in `config/live/forward.json`:
   - cash: lowvol_momentum, frog_in_pan, rs_momentum, momentum_12_1, residual_momentum, high52_trend, trend_pullback, sector_momentum;
   - futures: fut_turn_of_month and fut_basis_reversion, on NIFTY and BANKNIFTY.

   Each uses `research.runner.dataset(..., "forward")` and `runner.run` (engine 5 with the liquidity policy), with `fill_check` and
   `cost_check` on the result.
3. **`paper()`**: the paper broker (`india_quant.paper`) and `live.bridge`, **only for PAPER_APPROVED / PAPER_ACTIVE strategies. There are
   none**, so it replays nothing. It only opens the ledger and reports ₹1,00,000 untouched.
4. **Reports** in `<root>/live/reports/<date>.md`, `.json` and `latest.md`.

**Orders and brokers.** No module in `india_quant` imports a broker API (searched for kite, place_order and requests: none).
- **Network:** NSE archives and Yahoo only, through `urllib` with a generic User-Agent.
- **Live trading:** `LIVE_TRADING_ENABLED = False`, and the paper broker refuses to start otherwise.
- **The run cannot submit any order to anyone.**

## 2. Forward monitoring, not paper execution

| output | nature |
| --- | --- |
| prices, volumes, calendar | **observed**: NSE official end-of-day files; Yahoo for the index |
| forward trades, R, open positions | **simulated** by the research engine on observed bars (fills at modelled opens, closes and stops; estimated slippage and costs) |
| "signals for the next session" | **computed** from observed data |
| paper account | **nothing trades**: no strategy is approved. The ₹1,00,000 shown is an untouched ledger |

This is **forward research monitoring on end-of-day data**. The EOD replay bridge would only run for an approved strategy, and it is
documented as EOD replay, not live quotes.

## 3. Freshness, failures and safety: the defects

| # | finding | evidence | effect |
| --- | --- | --- | --- |
| F1 | **Futures and options data are not refreshed.** `futidx.parquet` and `optidx.parquet` are built by separate extract commands the daily run never calls | futures end 2026-10-30, cash 2026-11-09 | futures forward tracking is frozen |
| F2 | **The calendar lags the data.** The research calendar is the Yahoo Nifty 50 history, which lagged NSE by a session (11-06 against 11-09) and missed the Muhurat session | forward calendar ends 2026-11-06 | positions, closed trades and "next session signals" are computed on an older session than the report is dated |
| F3 | **The report's date is not the data's date.** The report is dated by the last NSE cash session, while each tracker uses its own calendar; nothing checks they agree | `2026-11-09.md` shows tracker sessions of 2026-10-30 | the report looks fresh when it is not |
| F4 | **Data runs one session behind (T+1).** `ingest` fetches only days before today (IST) | `pipeline.ingest`: `min(end, today - 1)` | an evening run on day D sees D-1 at best |
| F5 | **Failures are not reported.** Ingest failures are printed and the pipeline still exits 0; a failure in `fetch_reference` (Yahoo or NSE) raises and aborts the whole run with no report | code | a scheduled run can fail or go stale silently |
| F6 | **No run log.** No start, finish or data-timestamp record; output only to stdout | code | no audit trail for unattended runs |
| F7 | **No run lock.** Two concurrent runs both rewrite the processed files | code | possible corrupt parquet |
| F8 | **Processed writes are not atomic.** `pq.write_table` writes in place; an interrupted run leaves a partial file, and the next run fails at its first read | code | a crash that will not heal itself |
| F9 | **An interrupted raw write blocks that day.** The data file is written before its metadata; after an interruption the next run re-downloads and `StoreError` ("refusing to overwrite") is raised and not caught | `data/store.py` `put` | the same day fails on every run until fixed by hand |

**Safe already:**
- Same-date re-runs recompute deterministically and overwrite that date's report only.
- Missed days are caught up (fetch starts at the last processed session).
- NSE holidays are recorded as "not published" and re-checked for 3 days.
- The forward tracker is stateless, so it cannot corrupt earlier observations.

**Needs:**
- an internet connection (NSE archives, Yahoo);
- the PC awake;
- about 10 to 15 minutes (`process_cash` rebuilds everything);
- a task that runs only when the user is logged on, so no Windows password is stored.

**Timing.** Given F4, the data a run uses is complete from any time on the next day. After F4 is fixed, a run at about **20:30 IST**
would see the same day's files: NSE usually publishes in the evening, and the "not published" re-check covers late days.

## 4. Research clarifications

**Options volume and lot units.** `contracts` is the number of contracts, which is lots, in both NSE formats: legacy `CONTRACTS`, and
UDiFF `TtlTradgVol` from 2024-07-08. The check is NSE's own turnover, which equals contracts × lot × (strike + premium) for every
sampled contract:
- legacy file, 2024-07-04: 25.01 to 25.04 (NIFTY lot 25);
- UDiFF, 2024-07-10: 24.98 to 25.03 (lot 25);
- UDiFF, 2025-06-02: 74.75 to 75.10 (lot 75).

So 100 contracts traded is 100 lots, and a one-lot order is exactly **1 % participation**.

**The opt_bull_put_spread PBO stability study was completed:** pre-registration 8, `research/tester_validation/pbo_stability.json`,
development data only.
- **Perturbations:** 117 per setting, covering block counts 6 to 14, start shifts of 0 to 5 months, each year left out, and **100 seeded
  random subsamples** (seeds 0 to 99).
- **Cost settings:** no policy (E4), **base, adverse and severe**.
- **Result: unstable.** The base-cost pass holds in 43.6 % of perturbations, against 49.6 % for a no-edge synthetic market.

The synthetic 300-run study (pre-registration 9) is a **separate** methodology test of the gate's PBO rule, not a substitute for it.

## 5. Recommendation: NOT READY

Schedule only after:
1. **F1:** add the futures and options extract to the daily run.
2. **F2 and F3:** take the calendar from NSE's own sessions, or fail loudly when the calendar lags the data, and stamp every report with
   each dataset's last date.
3. **F5 and F6:** write a run log and an exit status, and make every failure end in a report that says so.
4. **F7 to F9:** add a run lock, atomic writes, and a raw store that recovers from an orphaned file.
5. **F4:** decide between T+1 and same-evening runs, and set the time to match.

Running it **by hand** today is safe: it cannot trade, and it does not touch research records. It is unreliable to leave unattended.

## 6. Repair (2026-11-11 and 12): every finding resolved and verified

| # | finding | resolution | verified by |
| --- | --- | --- | --- |
| F1 | futures not refreshed | The daily run rebuilds `futidx.parquet` (step `futures`, required). Options are not rebuilt: no tracked strategy consumes them, and their date is reported | real run: futures moved from 10-30 to **11-11**; both futures strategies processed through 11-11 |
| F2 | Yahoo calendar | The **forward** period's calendar is NSE's own sessions (every date with published cash data), so Muhurat and other special sessions are included and nothing is invented. Development and holdout keep theirs, so no research result moves. Yahoo is reference data only (market filter, futures basis), and a lag is reported | test: Muhurat session kept, no invented day; real run: calendar to 11-11 while Yahoo ended 11-09 |
| F3 | report dates | Every report shows generation time (UTC and IST), run id, the NSE watermark, and the last date of cash, exit series, futures, options, Nifty 50 and Nifty Bank, each read from its own file. Each strategy shows the last session it processed; one behind its data is marked **STALE** | tests; real report |
| F4 | T+1 | The daily ingest includes today. An unpublished day is recorded "not published" and asked again, never assumed. The watermark (`processed/manifest.json`, `complete_through`) advances only when every day up to it has both segments stored or both answered "not published", and processing and futures succeeded. It never moves backwards | tests; real run 1 fetched 11-11 the same evening; real run 2 asked for 11-12 (not yet published) and kept 11-11 |
| F5 | silent failure | Exit codes: **0** OK, **1** FAILED (a required dataset failed, is incomplete or is behind the watermark), **2** DEGRADED (optional reference failed or lags, or a tracker is stale), **3** LOCKED. Any failure writes `reports/<date>-FAILED-<run>.md`, `latest.md` and `latest_status.json`, with the errors, the dataset dates and the last good watermark. NSE and futures are required; Yahoo and NSE reference lists are optional | tests: NSE outage, missing futures, incomplete day, Yahoo outage, an unforeseen crash |
| F6 | no log | `live/runs/<run id>.json` and `runs.jsonl` hold the run id, command, start, finish, duration, status, exit code, sources, every dataset date, records fetched, warnings and errors. `live/logs/<run id>.log` holds everything printed | tests; real runs (1,117 s and 413 s) |
| F7 | no lock | `live/daily.lock` is created exclusively and holds the pid and the process's creation time. A live holder means exit 3 with nothing touched; a dead holder's lock is moved aside and reported. Liveness uses the Win32 API: `os.kill(pid, 0)` would kill the process on Windows | tests; **real**: a second run during run 2 printed LOCKED, exited 3 and wrote nothing |
| F8 | non-atomic writes | `india_quant.data.atomic`: stage, validate (row count read back), then one `os.replace`, for raw data, raw meta, validated and processed parquet, the futures and options extracts, reports and the manifest. Staging debris is cleaned at the start of each run | test: a crash before the replace leaves the last good file and no debris |
| F9 | blocked retry | Downloads are validated (zip, one CSV, parsed rows) before storing, so a truncated or invalid file is never stored and is retried. An orphaned raw file (crash between data and meta) is adopted when its bytes match, otherwise quarantined, so no manual deletion is needed | tests: interrupted write, different orphan, truncated zip, HTML error page |

**Files changed:**
- **New:** `india_quant/data/atomic.py`, `india_quant/live/runtime.py`, `tests/test_daily_reliability.py` (22 tests).
- **Modified:**
  - `india_quant/data/store.py`, `nse.py` and `pipeline.py` (`settled_through`, `ingest(include_today=)`, atomic writes);
  - `india_quant/futures/series.py` and `india_quant/options/chain.py` (atomic writes);
  - `india_quant/research/data.py` (forward NSE calendar, Yahoo window through the as-of day, refresh; an empty-merge bug fixed);
  - `india_quant/live/daily.py` (the orchestrator) and `forward.py` (per-strategy isolation);
  - `tests/test_data.py`: two fetch tests use real NSE fixture files, since downloads are now validated.

**Tests:** 529 pass. The failure-injection tests cover:
- an interrupted download;
- an invalid or truncated file;
- a missing futures file;
- a delayed or failed Yahoo source;
- a missing special session;
- a crash between staging and publication;
- two simultaneous runs, and a stale lock;
- retry after a failed run;
- repeated runs;
- missed sessions and catch-up;
- stale dataset and stale tracker detection;
- independently reported dates;
- no broker path.

**Real runs on `../qdata`:**

| | run 1 (2026-11-11, 23:46 IST) | run 2 (00:05 IST) |
| --- | --- | --- |
| exit | 2 DEGRADED (Yahoo index ends 11-09) | 2 DEGRADED (same) |
| NSE watermark / cash / futures | 11-11 / 11-11 / 11-11 | unchanged (11-12 not yet published, not assumed) |
| options | 10-30 (not consumed) | 10-30 |
| forward results | | **identical to run 1** |

The experiment registry and status file are byte-identical before and after (sha256), with 266 records and the hash chain verified.
opt_bull_put_spread is still REJECTED, and no holdout was read.

**Known remaining limitations:**
- The Yahoo index usually lags NSE by a day or two, so most evening runs end **DEGRADED (2)** until it catches up. On those sessions no new
  entry can be signalled. NSE's official index closes would remove this, but they are a new download source and were not added.
- ~~`process_cash` rebuilds the whole history each run: 7 to 19 minutes, and Yahoo split-confirmation requests.~~ Fixed in section 7.
- Processed files are replaced atomically one at a time, not as one versioned set. A crash between two files can leave cash newer than futures.
  That is detected (FAILED, watermark not advanced) and repaired by the next run from the immutable raw store.
- The lock is per machine.
- The run needs the PC awake and online.
- ETFs (GOLDBETA, LIQUIDBEES and others) are in the stock universe, a research finding not addressed here.

**Command and schedule.**

```
python -m india_quant.live daily --root ../qdata
```

- **When:** daily at **21:30 IST**. NSE's files were available by 23:46 IST on 11-11; earlier publication is normal, and a late file is asked
  again the next run.
- **Logon:** run only when the user is logged on, so no Windows password is stored.
- **Exit codes:** treat 0 and 2 as completed; alert on **1** (failed) and **3** (overlapping run).

**Verdict: READY TO SCHEDULE.**

## 7. Run time (2026-11-13): 51 minutes to under 5, same output

The scheduled run on 11-12 took **51 minutes** (the run before it 39). Timing each step separately showed where the time went:

| step | before | cause |
| --- | --- | --- |
| Yahoo split confirmation | 25 to 40 min | Each stored answer's key ended on the latest data date, so every night missed the cache and re-downloaded about 1,650 split histories, one request at a time. |
| cash processing | 344 s | Every validated day (2,692 files, 6.2 million rows) was re-read and turned into Python rows. |
| exit series | 127 s | The same full re-read. |
| F&O contract master | 82 s | 83 million F&O rows re-read. |
| futures series | 64 s | The same F&O re-read. |

**Fixes:**
- **Yahoo answers reused.** A stored answer is reused when it already runs through every split candidate of that stock (plus a day, the match window). A new download happens only for a stock with a candidate after its stored answer.
- **Stored answers found in one pass.** `RawStore.latest_metas` lists the stored answers once instead of searching a 16,000-file folder for each stock.
- **Incremental column cache** (`india_quant/data/colcache.py`, files in `processed/cache/`).
  - It keeps each validated day's rows, tagged with that day's file name, size and modification time.
  - A run reads only new or changed days. A rebuilt or deleted day is replaced or dropped.
  - The result equals one pass over every file. The cache is derived data, so deleting it costs only one full read.
- **Cash processing on arrays.** It keeps the same order, the same arithmetic and the same split-candidate rule (`_split_candidates_columnar`). Only candidate rows are turned into Python values.
- **F&O master incremental.** Each new day's partial aggregate is merged with the stored one: min of mins, max of maxes, sum of sums.
  - Contracts are now written in order of first appearance. Before, the order was whatever Arrow's hash grouping produced; the rows are the same.
  - Nothing reads that file in row order.
- **Per-step timings** are recorded in each run record (`timings_s`) and printed in the log.

**Verification:**
- **Real data.** The new code was run on the real data after the 11-12 scheduled run, which used the old code. Six processed files are identical in schema, rows and order:
  - `cash_eq_adjusted` (4,664,452 rows);
  - `corporate_actions` (2,335);
  - `split_candidates_unconfirmed` (1,830);
  - `instruments_cash` (11,808);
  - `cash_exit_series_adjusted` (515,262);
  - `futidx` (22,272).
- `fo_contracts` (273,900 rows) has identical rows; only their order changed, as described above.
- **Tests.** `tests/test_process_columnar.py` keeps the replaced row-by-row cash pass as the reference and checks identical files on synthetic data covering:
  - renames, EQ to BE to EQ moves, duplicate rows, a confirmed split, an unconfirmed jump, ISIN changes, null volumes and invalid rows;
  - random series for the candidate rule;
  - cache adds, changes, removals and an older day arriving late;
  - incremental against full F&O and futures builds.
- The suite passes: **537 tests**.
- **Real daily run** with fetch, 2026-11-13 IST:
  - **4 min 34 s**, exit 2 (DEGRADED: Yahoo index ends 11-11);
  - no new Yahoo split downloads;
  - NSE step 89 s, futures 1 s, reference 2 s, tracking 176 s (tracking ran alongside the test suite; about 70 s alone).

Nothing about the research changed: same engine, same protocol, same statuses, no holdout read.
