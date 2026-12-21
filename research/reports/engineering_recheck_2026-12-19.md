# Engineering and research recheck, 19 December 2026

## Research

- The variance-managed allocation was subjected to a prior-calibrated, chronological passive comparison over five development folds. It beat the calibrated passive return in 3/5 folds, but lagged it in 2024 and 2025. It had lower Sharpe in 3/5 folds. No promotion.
- The accounting audit now checks exact monthly decisions, sizes, all fills and every daily valuation. It also checks the passive accounts. All loaded ETF dates match the cash dataset (1,369 dates). The coverage test cannot detect a market-wide missing file.
- Fault tests reject missing or extra fills, missing decisions, wrong sizes, fees and corrupted metrics. A chronological regression verifies that a future price change cannot alter earlier outcomes or the prior-calibrated allocation.

## Engine recovery

The prior paper service had stopped. Both existing SQLite ledgers were backed up before restart in `../backups/paper-engine-restart-20261219-014434` and both backups passed hash-chain verification. The detached start was not durable in the tool environment, so a monitored forward service was used.

18 historical sessions from 23 November to 17 December were processed from validated local data. All 18 reports reconcile, with zero actual paper orders and fills. The latest shadow report has 33 forward sessions, 25 evaluated strategy versions, 492 hypothetical signals and zero qualifying signals. This is historical replay, not prospective evidence for the target shadow portfolios.

A service defect was found during recovery: heartbeat telemetry remained frozen through the complete backlog batch. The forward runtime now invokes a callback at each completed session, publishes heartbeat and checks operator controls before proceeding, and updates the heartbeat during idle polls. A controlled stop and restart loaded the patched implementation. An observed heartbeat advanced from 01:56:37 to 01:56:47 IST during the idle loop. The paper ledger had 58 events and the shadow ledger 55,546 events, both verified with zero issues. This verifies the monitored process during the tool session, not unattended persistence after it ends.

Focused tests: 21 research, broker recovery and readiness tests passed, 2 heartbeat tests passed, and 13 selected forward/session red-team tests passed.

## Release boundary

- All three `PAPER_ACTIVE` candidates remain isolated comparison accounts. 39 strategy families remain rejected by their recorded empirical tests.
- Validated and adjusted cash data stop on 17 December. An NSE archive DNS retry did not resolve, so 18 December is still missing.
- No official 2027 calendar circular was verified in the search. No dates were guessed.
- The separate readiness assessment shows no linked passing holdout, no qualifying portfolio edge, zero prospective observations and no live broker order route. Live execution remains locked. No real orders were submitted.

See `readiness_recheck_2026-12-19.json`, `variance_chronological_2026-12-19.json`, and `variance_audit_full_2026-12-19.json` for the detailed checks.

## Regression suite

The full suite started before the additional tests and heartbeat patch were created. It completed successfully: **1,334 passed, 1 skipped** in 1,963.38 seconds. The 21 focused checks and 15 heartbeat/forward red-team checks described above were run against the later changes and passed. The full suite result therefore covers the original collection, while the post-change focused results cover the added code and tests.
