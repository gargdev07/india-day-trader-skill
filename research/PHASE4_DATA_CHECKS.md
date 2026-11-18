# Phase 4 data checks (18 Nov 2026)

Both checks read only dates, file lists and archive manifests. No price, return or trade outcome was read.

## B10. gap_and_go: is the 5-minute history complete enough to run?

Pre-registered gate 9 (`research/PREREGISTRATION_GAP_AND_GO.md`): Kotak must have bars for at least 90 % of the
universe's stock-months, or the result is INCONCLUSIVE. Measured on the store `../market_history/kotak/5min`
(261 files) against liquid100_pit membership:

| sample | stock-months needed | with bars | coverage | missing, by year |
| --- | --- | --- | --- | --- |
| A, 22 Nov 2021 – 14 Nov 2024 (primary) | 3,700 | 3,145 | **85.0 %** | 2021: 33, 2022: 191, 2023: 180, 2024: 151 |
| B, 15 Nov 2024 – 13 Nov 2026, without the 50 seen | 1,809 | 1,430 | **79.1 %** | 2024: 29, 2025: 184, 2026: 166 |

**Cause:** the download of 17 Nov stopped part way through the alphabet. The last request logged is SUZLON
(`requests.jsonl`, 08:56 IST, just before the session), and the needed symbols from SUZLON to ZEEL have no file. This is
an interrupted fetch, not a gap in what Kotak serves.

**Not fixable by fetching:** HDFC (merged into HDFCBANK, July 2023) and MINDTREE (merged into LTIM, Nov 2022) are no
longer in Kotak's scrip master. That is the survivorship bias gate 9 already allows for. Together they are 34 of the
3,700 stock-months of A (0.9 %).

**To finish (in your own terminal, after the session, from the main checkout).** It asks for the Kotak access token,
hidden, and skips every symbol already stored:

```
python -m india_quant.broker.kotak history --symbols-file ../market_history/kotak/gap_and_go_symbols.txt --from 2021-11-22 --to 2026-11-15
```

Then this check is re-run. B10's one confirmatory run waits for coverage of 90 % or more, from a committed clean tree.

## B11. Post-results drift: is there a point-in-time archive of filing times for 2020–2025?

**No. B11 is NOT TESTABLE as specified.**

| source | what it holds | usable for B11? |
| --- | --- | --- |
| `../news_store/events.jsonl` | 2,329 live events: NSE announcements 2,102, NSE board meetings 55, RBI 97, SEBI 75 | No: first seen 16 Nov 2026 01:41 IST to 17 Nov 2026 15:38 IST only. The feeds are RSS and keep only the latest items. |
| `../news_history/gdelt_gkg1` | GDELT 1.0 daily GKG, 2020–2024 (39,848 / 55,045 / 49,291 / 78,332 / 91,087 records) | No: news **about** a company, not filings **by** it; day granularity, usable only from D+2; names matched with today's company list; nothing for 2025. |
| NSE corporate-announcement history (`www.nseindia.com/api/...`) | the exchange's own filing times | Not used: an internal website API behind a browser session, excluded in `docs/NEWS_SOURCE_AUDIT.md` |
| Licensed archives (NSE Data and Analytics, CMIE Prowess, LSEG, Factiva, RavenPack) | point-in-time filings | Paid: needs your approval to purchase |

The signal needs the time a results filing became public, to know whether the next open was tradable. A GDELT day
only says an article appeared somewhere that day and could be read two days later, which would put every entry
days after the drift begins.

**What would make it testable:**
- a licensed archive of NSE corporate announcements with timestamps (your decision and cost); or
- recording forward: the live news store has captured NSE announcements with first-seen times since 16 Nov 2026. After
  enough results seasons (at least 8 quarters) the drift could be tested on that record alone, out of sample by
  construction.

The news gate stays as it is: a risk veto, not a signal.
