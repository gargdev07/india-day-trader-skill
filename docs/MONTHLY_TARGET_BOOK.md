# Monthly cash targets, historical replay and shadow evaluation

The v7 account figures below predate the 16 December 2026 split accounting fix.
The earlier replay added the full split ratio to existing shares. Do not use
those figures for strategy selection. The corrected December 16 replay reports
are in `research/reports/*_default_2026-12-16.json`. The separate
`*_sector_sensitivity_2026-12-16.json` reports use a 100% sector cap only to
measure sensitivity to missing historical classifications. They cannot qualify
a strategy for live execution.

The monthly momentum strategies now have a dedicated portfolio runtime. The earlier daily bridge continues to process the strategy types it already supports. It reports monthly hold-while-selected strategies separately so they cannot enter its stop-based sizing and calendar exits.

## Shared model

- The controller ranks eligible names after a completed monthly session, records the input manifest and strategy fingerprint, and saves the ranked target to the paper ledger. It takes up to ten names under the current account policy. Their original weights are normalised within that selection. Retained holdings keep their shares. This differs from the original fifteen-name research configuration.
- Both paths use the same paper broker, order limits, transaction cost model, latency, cash reservations, partial fills and rejection logs. Allocation uses at most the configured ₹70,000 sleeve of a ₹100,000 account. An opening batch uses the cash and slots on hand before its sells. Release of cash for a later session is a model assumption. Verify the actual settlement policy before relying on it.
- The broker reserves full downside exposure for cash portfolio entries without stops. Existing stop-based strategies retain their stop requirements. The portfolio book measures daily and weekly loss from the preceding closing equity, using the prior week close for weekly loss. Missing closing marks invalidate that risk reference. A rejected or partial sell leaves the inventory in the book.
- The quote path runs the existing news gate for buys and records its inputs and verdict. Exits remain available. An interrupted batch is visible in the ledger and requires reconciliation. The quote source is recorded with file hashes.

## Run the development replay

```powershell
python -m india_quant.research.target_replay mom2_plain --root ../qdata --start 2025-07-01 --end 2025-10-31
```

The replay uses adjusted data for ranking and raw validated NSE cash prices for fills and marks. It uses a synthetic opening observation with assumed volume derived from prior sessions, followed by a later observation at the same raw open. Spread, latency and participation are modelled. It never uses the full day's later volume as opening liquidity. Opening orders expire before the closing mark. Verified whole-share bonuses and splits adjust the ledger before the first ex-date quote. Bonus shares count toward equity on the ex-date and remain unavailable for sale until their verified listing date. A corporate action or identity transition without a verified mapping stops the run. Available exchange-calendar coverage limits the replay. Sector classification uses only archived source versions received by the decision timestamp. Unclassified names share the configured sector exposure cap.

| Strategy | Coverage through | Modelled fills | Account return | 70% NIFTYBEES price / 30% cash |
| --- | --- | ---: | ---: | ---: |
| Plain momentum | 31 Oct 2025 | 18 | +25.32% | +113.50% |
| Low-volatility momentum | 31 Oct 2025 | 40 | +36.30% | +113.50% |
| High52 | 31 Oct 2025 | 100 | +15.03% | +113.50% |

All three corrected replays cover the full requested period without an unresolved held action. The action audit reconciled DIXON's 5-for-1 split, SALASAR's 1-for-1 bonus, RAMASTEEL's 5-for-1 split, KPIGREEN's 1-for-1 bonus, and GPIL's 2-for-1 split where held. See the [verified action references](../config/research/cash_share_actions.json) and the [low-volatility replay summary](../research/reports/mom2_lowvol_target_account_replay_v7_2020-07_to_2025-10.json). All results are still invalid for candidate ranking: no dated historical sector labels were available, all sector inputs were `UNKNOWN`, and risk limits/suspension curtailed trading. Every strategy underperformed the stated price ETF/cash mix in this model. The comparison also uses price-only ETF data without ETF execution fees or dividends. Do not treat these returns as expected performance; obtain point-in-time sector classifications and observed execution evidence before comparing candidates.

## Capture a forward decision and evaluate observed quotes

Run the status command to check the local calendar and cash-data watermark. After the completed cash data is available on the first verified monthly session, run capture. It uses today's clock and refuses an older decision date. During subsequent sessions, record all held and candidate names with the existing feed recorder and normalizer. After each session, pass the complete normalized files for that one day. The shadow book uses first-minute quotes to submit paper intents and later observations in the second minute to simulate fills. It checks the news journal as of the proposed entry time. Use a dedicated equity series with known permissions and verify the recorder identified the required names.

```powershell
python -m india_quant.live.target_shadow status mom2_plain --root ../qdata
python -m india_quant.live.target_shadow capture mom2_plain --root ../qdata
python -m india_quant.live.target_shadow observe mom2_plain --root ../qdata --day YYYY-MM-DD --quotes <normalized-files> --news ../news_store
```

The shadow ledger is under `qdata/live/target_shadow`, separate from the existing paper accounts. Process observations in date order. On later rebalance days, process that session before capturing its replacement target. Shadow observations are simulated fills with recorded quotes. Quote collection is still operated separately, and historic journal files cannot substitute for a target recorded before those quotes.

The remaining work includes acquiring dated sector and instrument histories, reconciling corporate entitlements and settled sellable inventory, collecting reliable opening quotes for every target, and evaluating the corrected model against cost- and risk-matched alternatives. A monthly run using validated data does not qualify any strategy for real orders.

## Automated prospective coordination (19 December 2026)

The usual daily CLI for the configured qdata home now calls `india_quant.live.target_daily` after the data run completes successfully or with warnings. It writes a separate `qdata/live/target_shadow/daily_status.json`. `--no-target-shadow` disables this additional paper-only step. The coordinator refuses non-primary calendar dates, unfinished sessions and stale publication watermarks. It handles only today's session, so it cannot manufacture historical observations. It captures the initial monthly decision on the first verified session, observes a prior capture using today's closed recorder and matched normalized follower journals, and captures replacements only after a qualifying observation. Existing partially processed batches are not replayed automatically. All orders remain simulated. Run the read-only coordinator without `--execute` to inspect the current plan.

The session supervisor also includes symbols from verified prior target captures and open target-book positions in the market-data subscription list, in addition to its normal universe. Missing or invalid instrument subscriptions still leave evidence incomplete. This does not establish unattended scheduling or successful live feed coverage: the actual Windows Task Scheduler query is currently denied by the execution environment, and the next trading day must supply real broker quotes and validated cash data.

### Continuity guard

After the initial capture, the manual observer and daily coordinator require every earlier primary cash session to have a quote source, opening batch, batch completion and closing snapshot. NSE special sessions count, while verified holidays do not. An unverified calendar blocks the operation. Missing days are listed in the readiness report; the coordinator does not skip them or fabricate marks. Recover only from the genuine recorded journals in date order before continuing; a missing journal or unresolved corporate action requires reconciliation rather than a historical simulation. Sessions with incomplete quotes or unpriced equity remain ineligible for release even if their accounting batch closed.

### Observed execution coverage (20 December)

The target shadow uses actual two-sided price and depth observations only. A last-price-only event cannot fabricate spread or order-book quantity. For every accepted opening order, the observer records whether a fresh, distinct depth quote arrived at or after order activation and before the end of the second minute. A missing execution-window record, missing required quote or fill with modeled spread disqualifies the session in the readiness audit. Such records can still be accounted for in date order, but do not satisfy prospective evidence. This is a stricter qualification rule, not proof of exchange fills; all target-shadow fills remain simulated.

### Source verification (20 December)

The observed normalized opening window now has a second, independent decode from the raw journal. The ledger binds the exact raw, metadata and normalized file sets and content hashes. The daily coordinator audits those retained sources before continuing. Unknown or stale capture-day sector classifications cannot qualify a release, even where the paper simulation tolerated an UNKNOWN classification. Local hashes prove consistency with the committed files, not exchange-signed authenticity or actual executions.

### Closing account evidence

Prospective observations commit the prior and current validated cash archive hashes. Readiness independently reconstructs the closing NAV and verifies exact held-symbol marks, cash, costs and realized P&L, and rejects unfinished orders. An archive replacement or missing proof requires reconciliation before automatic continuation. The recorded positions are simulated, not broker holdings.
