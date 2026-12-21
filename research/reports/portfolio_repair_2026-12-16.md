# Portfolio replay repair, 16 December 2026

## Release decision

No candidate is ready for real-money trading on 17 December. The current build has no verified live Kotak order route. The readiness check also reports no passing current-engine holdout, no approved portfolio comparison, stale cash data and zero observed shadow sessions. No live orders were sent.

## Accounting repair

The replay added the full split ratio to existing shares. For a 5-for-1 split it therefore created 6 shares per original share. The correction adds 4 for a 5-for-1 split and continues to add the full bonus ratio for bonus issues. Regression tests cover both cases. The replay also now includes Aarti Drugs' 3-for-1 bonus, ex-date 30 September 2020 and listing date 12 October 2020. The exchange action record and company report support the dates. See the sources in `config/research/cash_share_actions.json`.

The v7 account reports and earlier figures are superseded. Use the December 16 reports for the corrected calculations.

## Corrected account replays

The window is 1 July 2020 through 31 October 2025, with ₹100,000 starting capital. All three use synthetic daily opening fills and the existing risk limits. Historical sector labels are missing, so the sector cap groups unrelated names under UNKNOWN. These figures cannot establish a production ranking.

| Candidate | Return | Max drawdown | Fills | First risk interruption |
| --- | ---: | ---: | ---: | --- |
| plain | 19.16% | 5.23% | 18 | Daily loss lock, 26 Oct 2021 |
| high52 | 15.03% | 3.36% | 100 | Four-loss suspension, 2 Dec 2021 |
| lowvol | 28.79% | 5.25% | 40 | Daily loss lock, 1 Feb 2023 |

The price-only 70% NIFTYBEES and 30% cash benchmark returned 113.50% with 13.10% maximum drawdown. It excludes ETF execution fees and dividends, so the comparison is incomplete. The accounts continued marking existing holdings after locks. Risk events and fill dates are recorded in each report.

A separate sensitivity run raised the sector cap to 100% inside the research replay only. Plain returned 54.49%, high52 8.97% and lowvol 46.35%. All three hit the daily loss lock on 31 August 2020. This is not the production risk policy and does not supply missing sector classifications.

## Remaining work

1. Restore the missing cash sessions after 10 December when the NSE archive is reachable. The incremental attempt failed with DNS error 11001. Build and verify only the missing sessions, then refresh the adjusted data.
2. Obtain dated sector classifications and complete observed execution inputs for the candidate universe. Evaluate on genuinely unseen data with consistent costs and benchmark assumptions.
3. Review the broker route, account reconciliation and applicable exchange requirements before enabling real orders. The current Kotak adapter only creates dry-run requests.
4. Capture and reconcile prospective paper observations. The current readiness check reports zero of the project's 20 required sessions.

## Verification

The full suite reported 1,293 passed, 1 skipped and 3 failed before the final corrections. The three failures were a stale strategy status test, an em dash in a report and stale trial counts. The focused rerun after corrections passed 90 tests. A partial news run could overwrite the batch evidence, so the original Git version was preserved and partial outputs now use separate files. Trial counting deduplicates the archived and current variants.

The historical news archive is the exact file from Git commit `b79e112e71111405221e9e495560a1cbe78170ad`, with SHA-256 `dc4295b48dc7d188763e34c4fafc3053f5c98d001cdeb0c65507179c16deb0e2`. It records an earlier protocol and is used for counting prior trials, not as current performance evidence.


## Replay repair follow-up

The position-cap experiment limits each holding to 2.5% of the 70% portfolio sleeve. The maximum modeled account exposure is 17.5%. These are diagnostic settings and do not change the production risk policy.

The replay now stops when a held position lacks a valid cash close. An earlier high52 run carried the Hexaware price for 1,236 sessions after trading ceased. Its full-window result is withdrawn. Earlier default and sector sensitivity results also require rechecking under this rule before any comparison is used for approval.

| Candidate | Coverage through | Modeled return | Max drawdown | Status |
| --- | --- | --- | --- | --- |
| plain | 23 Mar 2022 | 13.48% | 3.36% | Stopped at NDL corporate action |
| high52 | 30 Oct 2020 | 2.50% | 0.54% | Stopped at HEXAWARE missing close |
| lowvol | 31 Oct 2025 | 11.79% | 3.53% | Full window with an assumed APLAPOLLO bonus listing date |

The lowvol price-only benchmark at matching maximum exposure returned 28.37%. Lowvol had a four-loss suspension on 2 December 2021. The benchmark excludes ETF fees and dividends, and the replay uses synthetic opening liquidity. None of these results qualifies for live use.

Added sourced split records for SAREGAMA, STEELXIND, TDPOWERSYS and IONEXCHANG, plus bonus records for IEX and RAMASTEEL. The action file retains source links. The APLAPOLLO listing date remains an explicit assumption. NDL requires a verified tradability date and instrument identity reconciliation. HEXAWARE requires a documented delisting treatment or a point-in-time exit model.

The focused regression suite passed 56 tests. The trial register check passed. The read-only readiness check for lowvol returned false, including stale data through 10 December, no passing current-engine holdout, no verified broker route and zero of 20 required shadow sessions. No real orders were submitted.
