# News intelligence architecture

`india_quant.news` turns openly published exchange and regulator feeds into an auditable event record. It also provides one
narrow control: an **entry gate** that can refuse a NEW paper entry. Its limits:

* It never places, sizes, exits or closes anything.
* It never loosens a limit.
* It is never asked about an exit or a position-reducing order.

No language model is used anywhere in the path. The classification is a fixed, versioned rule table.

## Pipeline

```
source adapters (RSS, rate-limited)  ->  RawItem
  -> classify (rule table, headline first)  -> category, severity, confidence, lexical sentiment (research only)
  -> entity resolution (exact normalised names; ambiguous = reported, never guessed)
  -> canonical NewsEvent (id, IST published / first-seen times, scope, symbols, ISINs, sectors, indices, expiry, ...)
  -> dedupe (same id; same headline from another source within 6 h)  -> correction linking (48 h)
  -> NewsStore: append-only, hash-chained events.jsonl (event / update / health records)
  -> NewsGate.check(order, now)  -> (ok, reasons, detail)  -> Engine(entry_gates=[gate]) -> ledger
```

| module | role |
| --- | --- |
| `news/sources.py` | adapters: `NSEAnnouncements`, `NSEBoardMeetings`, `RBIPress`, `SEBIUpdates`, `PublisherRSS` (headlines only). `fetch()` is rate-limited on our side, sends no cookie or credential, and raises `SourceError` on any failure. `parse()` is pure and is tested on fixtures. |
| `news/schema.py` | `RawItem`, `NewsEvent` (every field in the directive's canonical schema), stable `event_id` |
| `news/classify.py` | rules R01 to R20 plus R02a, each with a category, severity 1 to 5 and a decay in hours. The headline or subject decides. A match only in the body gets confidence 0.4 and severity at most 3. Source overrides apply. |
| `news/entities.py` | `EntityResolver`: NSE `EQUITY_L.csv`, the Nifty 500 list in qdata, and the Kotak scrip master when a recorded day has one. Institutions are blanked first ("Reserve Bank of India" is never Bank of India). Where two names match, the longer wins. One-word names count only when capitalised, at least 5 letters, whole-word and not a common word. |
| `news/store.py` | `NewsStore` (append-only, hash chain, `verify()`, incremental `refresh()` by byte offset, queries filtered on `first_seen_at <= now`) and `Ingestor` |
| `news/risk.py` | `NewsGate`, the only consumer that affects trading |
| `news/service.py` | `NewsService`: polls the due sources, records each source's health, backs off on HTTP 429, and contains parser faults |
| `news/__main__.py` | `poll`, `run --until 15:40`, `status`, `verify`, `demo` |
| `news/demo.py` | the offline demonstration (10 criteria) on fixtures labelled SYNTHETIC |

## Process isolation

The news service runs as **its own process**:

```
python -m india_quant.news run --until 15:40
```

The intraday runtime only reads `../news_store/events.jsonl`. A provider outage, a slow feed or a parser exception therefore cannot stop:

* the Kotak recorder;
* the paper runtime;
* the daily engine (PID 33000).

None of those can touch a ledger either. The daily engine is not wired to the gate: `Engine(entry_gates=None)` is the default, so its behaviour and its records are unchanged.

## The gate's rules

For a new entry in instrument S at time T, the gate uses only events first seen at or before T, and only health records stamped at or before T. A replay therefore gives the same answers.

1. **Sources (fail closed).** A mandatory source (`nse_announcements`) that is failing, stale, has never reported, or last reported more than 900 s ago refuses every new entry.
2. **Market.** An active market-scope event of severity 5 or more (for example a market-wide circuit breaker or a trading halt) refuses every new entry.
3. **Scheduled.** S has a board meeting (results, fund raising) whose window covers T: from 18 h before the meeting date to 30 h after it.
4. **Company.** An active event on S with severity 4 or more and relevance 0.5 or more, not stale on arrival and not superseded. The gate restricts on impact, not on tone, so a strongly positive event restricts too.
5. **Modes** (per strategy, `config/intraday/intraday.json` `"news": {"mode": ...}`):

   | mode | rules applied |
   | --- | --- |
   | `ignore` | 1 and 2 |
   | `filter` (default) | 1 to 4 |
   | `event_restrict` | 1 to 3 |
   | `confirm` | 1 to 4, plus a confirming company event within 24 h |

An event is active from first seen until its expiry (published time + the category's decay). It also needs novelty above 0: an item first seen more than 24 h after publication restricts nothing. Sentiment is recorded for research only. It never sets a direction and never closes a position.

## Engine integration

`Engine._route` asks the gates only when all three hold:

* `order.role == "entry"`;
* the order is not position-reducing;
* the activation gate has already allowed the order.

The gates are asked before the engine's own risk limits. Each answer is written to the ledger as `engine_risk_decision` with `layer="news"`, and carries the reasons and the events used. If a gate raises an exception, the entry is refused (fail closed for new risk). Telemetry has a `news` section; a mandatory-source problem marks the runtime `degraded`.

## Determinism and audit

* Event ids are stable across restarts and re-polls.
* The store is never rewritten.
* `verify()` detects any edited line.
* A restart reloads the file exactly.
* The demonstration replays a recorded day twice through the engine and gets identical ledgers (criterion 9).

## Known limits

* **No historical news.** Permitted sources keep only a short window, so no news-aware backtest is possible (`docs/NEWS_BACKTEST_COMPARISON.md`).
* **Exact-name resolution.** It is conservative: a company written differently from its listed name goes unresolved and restricts nothing. A resolution error therefore errs towards not restricting, and the mandatory-source rule is the backstop.
* **Board meetings.** The feed may carry nothing on a given night (it was empty on 16 Nov 2026 01:41 IST). Scheduled-results protection then depends on the announcements feed and on the feed being populated before the session.
