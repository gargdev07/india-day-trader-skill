# Daily forward run: readiness audit (2026-11-11)

Read-only audit. Nothing was scheduled, no Windows setting was changed, no broker was touched. **Verdict: NOT READY TO SCHEDULE.**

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
