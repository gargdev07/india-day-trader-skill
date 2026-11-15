# Final system validation

**Batch 3 re-check (16 Nov 2026, about 04:00 IST):**

* full suite **990 passed**, 0 failed;
* process 33000 running, heartbeat 03:49;
* daily ledger 18 events, chain intact (read-only);
* scheduled-task hash `B49F1E55...58B8009`, unchanged;
* `LIVE_TRADING_ENABLED` False;
* research registry 325 records, chain intact;
* strategy lock ok;
* protocol v20 locked;
* no em dashes;
* `git diff --check` clean.

The rest of this page is the earlier pass.

Run on 16 Nov 2026, 01:40 to 02:10 IST, on this PC. Every line below is an executed check with its result.

## Production daily engine: checked read-only, untouched

| check | result |
| --- | --- |
| process 33000 | running (python, started 14 Nov 2026 13:35:22) |
| `engine_status.json` | state `running`, mode `forward`, heartbeat 16 Nov 01:38:55, no kill switch, not halted |
| ledger `../paper_engine/ledger.sqlite` | 18 events, hash chain intact. It was opened read-only (`mode=ro`) and last written on 14 Nov 13:35:11. |
| engine log | "no new session after 2026-11-13" every 10 minutes (the weekend), no errors |
| scheduled task "INDIA QUANT daily forward run" | Definition SHA-256 `B49F1E55...58B8009`, unchanged from the recorded value. Next run 16 Nov 21:30. |

The task's last run was at 16 Nov 00:38:47 with result 1. That is a catch-up run after the PC woke. The likeliest reading is that it exited because the engine lock is held by the running process 33000. This was not investigated further and nothing was changed: the task, the process and the engine home were not touched.

## Safety

| check | result |
| --- | --- |
| `india_quant.safety.LIVE_TRADING_ENABLED` | `False` |
| broker order submission | None in code. The only mention of `place_order` is a documentation reference in `broker/kotak/dryrun.py`'s docstring. That dry-run module validates and journals; it has no network call. |
| strategy status | 35 REJECTED, 3 RESEARCH (not testable). None is approved, and no status was changed in this pass. |
| research registry | `research/experiments.jsonl`: 266 records, hash chain intact. sha256 `f4c0a827...a452e41` is the same before and after the master report, so nothing was appended. |
| holdout | sealed; not opened for any strategy |
| qdata | read only; not modified |
| news gate | It can only refuse new entries. Exits are never asked, and a gate failure refuses (tests and demo criterion 7). |
| secrets scan of every modified or new file | No real credential or mobile number. The only matches are test placeholders (`tok-SECRET-123`, `+919876543210`, `+919999999999`) and a docstring example. |
| em dashes (repository rule) | none in modified or new files |
| `git diff --check` | clean |

## Demonstrations

| command | result |
| --- | --- |
| `python -m india_quant.news demo` | ALL 10 CRITERIA PASS (synthetic fixtures) |
| `python -m india_quant.news poll` (real public feeds) | 4 sources ok; 14 events; store chain intact |
| `python research/master_report.py` | 38 strategies: 35 REJECTED, 3 NOT_TESTABLE_INSUFFICIENT_DATA. Recomputed metrics agree with the registry. |

## Test suite

See `INDIA_QUANT_COMPLETION_REPORT.md`, section "Test suite", for the full-suite result after the last change.

## Not validated (stated, not claimed)

* **A live Kotak market session through the paper runtime.** None has run yet. The first is Monday 16 Nov, started by the user; see `docs/KOTAK_LIVE_SESSION_RUNBOOK.md` section 2.1. Kotak was validated only by the closed-market preflight (12 of 12 checks, 16 Nov 00:46).
* **Any profitability claim.** None is made: no strategy passes the protocol.
* **News-aware performance.** NOT TESTABLE without licensed historical news (`docs/NEWS_BACKTEST_COMPARISON.md`).
