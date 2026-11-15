# News validation report

Evidence for the news engine, in four groups:

* real ingestion from the live public feeds;
* the offline demonstration on SYNTHETIC fixtures;
* the test suite;
* defects found on real data and fixed.

None of it is evidence of predictive value: the gate is a risk control, not a signal.

## 1. Real ingestion (public feeds, 16 Nov 2026 01:41 IST)

`python -m india_quant.news poll` into `../news_store`:

| source | state | items | new | seconds |
| --- | --- | --- | --- | --- |
| nse_announcements | ok | 4 | 4 | 0.76 |
| nse_board_meetings | ok | 0 | 0 | 0.18 |
| rbi_press | ok | 10 | 10 | 1.63 |
| sebi | ok | 0 | 0 | 0.48 |

Store: 14 events; `python -m india_quant.news verify` reports the chain intact; `status` shows no mandatory-source problems. What was resolved:

| headline (shortened) | category, severity | scope | entity |
| --- | --- | --- | --- |
| Ecos (India) Mobility & Hospitality Limited: Investor Presentation | earnings_guidance, 3 | company | ECOSMOBLTY (resolved) |
| Ecos (India) Mobility & Hospitality Limited: Press Release | quarterly_results, 3 | company | ECOSMOBLTY (resolved) |
| E To E Transportation Infrastructure Limited: Investor Presentation | earnings_guidance, 3 | company | unresolved, relevance 0 |
| Aarti Surfactants Limited: Cessation | management_change, 3 | company | AARTISURF (resolved) |
| Reserve Bank of India imposes monetary penalty on One Mobikwik Systems | regulatory_action, 4 | company, relevance 0.8 | MOBIKWIK (resolved) |
| RBI auctions, T-bill results, balance of payments, weekly statistics (9 items) | rbi_announcement, 2 to 3 | market | none |

Notes on this run:

* E To E Transportation is an SME listing that is not in the reference names. It stays unresolved and restricts nothing, as designed.
* The MOBIKWIK penalty was published Fri 13 Nov 17:30 with a 48 h decay, so it is not active on Monday.
* No item reaches the market-wide block (severity 5).

## 2. Offline demonstration (`python -m india_quant.news demo`), SYNTHETIC fixtures

All 10 criteria PASS:

1. Feeds parse with IST published and first-seen times.
2. Duplicates merge (two sources, one event); a re-poll adds nothing.
3. A revised filing supersedes the original, which stops restricting once the revision is seen.
4. Entities: an exact name resolves; "Reserve Bank of India" is never Bank of India; an ambiguous name is reported with its candidates; an unknown name stays unresolved.
5. An item first seen 41 h after publication restricts nothing (novelty 0).
6. The gate:
   * refuses a severe company event, a scheduled-results window, a market-wide event and a stale mandatory source;
   * allows a clean instrument, and allows an instrument before its event was first seen.
7. Exits are never gated. On the fixture recording, TESTTHIN's protective stop (placed 09:26) stays working after TESTTHIN's severity-4 event (09:40), and the gate was never asked about it.
8. In the engine: TESTCO entries are refused, and the ledger records the events used; TESTTHIN trades.
9. A replay gives an identical ledger (3,433 events).
10. A network outage and a parser fault are recorded as source health; the store stays intact; no exception escapes.

## 3. Tests (`tests/test_news.py`, 59 tests, all pass)

| area | what is covered |
| --- | --- |
| Parsing | NSE, RFC 822 and SEBI times; cp1252 and replacement characters; invalid XML; publisher feeds keep headlines only; stable ids |
| Classification | headline first; body-only matches at low confidence with severity capped; RBI penalty on a named company; determinism |
| Entities | normalisation; resolved, ambiguous and unresolved; the Reserve Bank case; one-word names (capitals, word boundaries); ambiguous names never guessed in text |
| Ingestion | scopes; re-poll; cross-source merge; corrections; stale-on-arrival; unattributed regulator items; unresolved companies; replay determinism; round trip |
| Store | restart reload; tamper detection; refresh from another writer; partial last line; no look-ahead in queries |
| Gate | evidence in answers; before first seen; expiry; clean instrument; stale, failing, missing and old health; health from the future ignored; recovery; market-wide; scheduled window; all four modes; `ignore` still fails closed; the gate never writes |
| Service | outage then recovery; 429 back-off; parser fault contained; rate limit; no cookie or authorisation header |
| Engine | the demo's criteria; a raising gate refuses every entry and is asked only about entries; the daily engine has no gate by default |
| Telemetry | a stale mandatory source marks the runtime degraded with a `news:` reason |
| Mutations | Each safeguard is removed in turn and the guarding property is shown to fail: the first-seen filter (look-ahead), fail-closed sources, the institution stoplist, supersede linking, the entry-role check, gate exception handling. |

## 4. Defects found on real data, and fixed

| defect | fix |
| --- | --- |
| An RBI penalty on one company became a severity-5, market-wide block, because boilerplate in the body matched and regulator items defaulted to market scope. | The headline or subject now decides, and a body match gets low confidence. Rule R02a was added. A regulator item naming a company becomes company scope. Only `MARKET_CATEGORIES` can be market-wide. |
| "Reserve Bank of India" resolved to BANKINDIA. | An institution stoplist is blanked first, and the longest match wins. |
| RBI returned HTTP 406. | `Accept: */*` |
| RBI text arrived in cp1252. | It is decoded as cp1252 when the bytes are not UTF-8, and U+FFFD becomes an apostrophe. |
| Kotak scrip-master descriptions are truncated, so names did not match. | NSE `EQUITY_L.csv` (full legal names) was added as the first name source. |
| One-word names lost their word boundaries during an edit, so "Infosys" no longer matched. | Restored, with a regression test (`test_one_word_names_need_capitals_and_word_boundaries`). |

## Not yet evidenced

* A live market session with the news service and the runtime running together. The first one is the Monday session the user starts; see the runbook.
* Board-meeting and SEBI feed content: both feeds were empty at 01:41 IST.
