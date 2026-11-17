# Daily engine restart: procedure awaiting approval (prepared 16 November 2026, 22:15 IST)

**Nothing here has been run except the read-only pre-check. The engine has not been stopped or restarted.**

## Why

The running daily engine (pid 24264, started 11:23 on 16 Nov) holds the old loader in memory. That loader keeps one
version per strategy name. Until it restarts:

- 8 newer versions are never evaluated: breakout_20d@2, bull_flag@2, high52_trend@2, oversold@2, oversold_bounce@2,
  reclaim_ma20@2, momentum_12_1@2, momentum_12_1@3;
- for those 7 names, the session is evaluated by the **newest** version's rules but recorded under the **version 1**
  name. The records are then mislabelled. The ledger is append-only, so a mislabelled session cannot be removed
  afterwards, only annotated.

The fix (`engine/shadow.py candidates()`) is in the frozen code and is loaded only by a restart.

## Pre-check result (read only, 22:14 IST): ALL PASS

Record: `../backups/paper_engine-20261116T221401/precheck.json`

| # | Check | Result |
|---|---|---|
| 1 | Process | pid 24264 holds the lock, state running, heartbeat 275 s old, kill switch off |
| 2 | Inbox | no pending command, no pending event |
| 3 | Backup | both ledgers copied with SQLite's online backup; hash chains intact; event counts equal the live ledgers (20 and 9,273) |
| 4 | Actual paper positions | none: the paper ledger has no fill (no approved strategy has traded) |
| 5 | Loader compatibility (tested on the backup copy) | 25 strategies load; the 17 existing keys stay version 1; 8 new keys added; every open and pending shadow position maps to a loaded strategy; re-evaluating the last session is refused as "already evaluated"; the ledger is not changed |
| 6 | Scheduled task | definition saved; SHA-256 `B9E3D47E…6E6515` |

An earlier run at 22:01 failed check 1 only: the PC had been in standby from 19:16 to 21:59, so the heartbeat was stale.

## Procedure (to run only after approval)

Run from `india-day-trader-skill`. Stop at the first step that does not give the expected result.

1. `python scripts/daily_engine_restart_precheck.py` → must end with `ALL PRE-CHECKS PASS`.
2. Confirm the nightly data run is not in progress: `../qdata/live/daily.lock` must not exist (or its process must
   have ended). The engine is not restarted while the data is being written.
3. `python -m india_quant.engine stop --reason "restart to load every strategy version"` → must print
   `engine stopped (pid 24264)`. This is the engine's own graceful stop: it finishes its current event first.
4. `python -m india_quant.engine start --forward --data-root ..\qdata` → must print `engine started: pid <new>`.
5. Verify:
   - `../paper_engine/logs/engine.log` shows `engine started … recovery: {'actions': [], 'reconcile_problems': []}`;
   - `python -m india_quant.engine status` shows `"running": true` with the new pid;
   - both ledgers' event counts are at least the backed-up counts and their chains verify;
   - the scheduled task's SHA-256 is still `B9E3D47E…6E6515` and its next run is 21:30;
   - after the next evaluated session, `shadow/reports/latest.json` lists 25 strategy keys.

## Rollback

1. `python -m india_quant.engine stop --reason "rollback"`.
2. Copy `ledger.sqlite` and `shadow/shadow_ledger.sqlite` back from the backup folder (only if a ledger is damaged).
3. Start again with step 4.

## What the restart does not touch

The scheduled task, qdata, the research records, the intraday books and the session supervisor.
