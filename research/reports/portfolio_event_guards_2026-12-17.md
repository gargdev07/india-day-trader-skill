# Portfolio event guards, 17 December 2026

## Result

All three development replays reached 31 October 2025 with no stale marks or assumed corporate-action listing dates. The results remain research sensitivities. None beat the price-only benchmark.

| Candidate | Return | Max drawdown | Fills |
| --- | ---: | ---: | ---: |
| plain | 12.03% | 3.14% | 82 |
| high52 | 5.62% | 0.85% | 82 |
| lowvol | 11.62% | 3.67% | 70 |
| Matched 17.5% NIFTYBEES and 82.5% cash | 28.37% | See individual reports | |

The window starts 1 July 2020. Each holding is capped at 2.5% of the 70% portfolio sleeve. The benchmark excludes ETF costs and dividends. Opening fills use modeled liquidity and cannot establish achievable live returns.

## Policy

Profile 2 exits after a public delisting notice and quarantines NDL and APLAPOLLO after their public bonus notices while their tradability dates remain unresolved. The notice date itself is excluded because publication times are unavailable. The quarantine remains in force for the rest of the replay. The sourced notices are in `config/research/cash_event_notices.json`.

Earlier profiles and their reports are retained for the trial register. The guarded policy is a new research variant and requires separate validation. No holdout was opened for this experiment.

## Reproduce

From the repository root, run `python research/run_public_event_guards.py --root ../qdata --profile 2`. The three JSON reports have the suffix `_public_event_guards_v2_2026-12-17.json`. Run `python research/trial_count.py` after adding reports.

## Release status

No candidate is approved for real-money execution. Current readiness also requires fresh validated data, a verified broker route, passing held-out evidence and reconciled prospective paper observations. The guards and sizing sensitivity do not alter the live risk configuration.
