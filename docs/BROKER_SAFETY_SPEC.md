# Broker safety specification (Kotak Neo)

This specification tracks the work required before real order submission. The offline order recovery check below is implemented. Real order submission is disabled in three ways:
- `india_quant.safety.LIVE_TRADING_ENABLED = False`;
- the only Kotak order code, `india_quant/broker/kotak/dryrun.py`, imports no network module, and a test checks this;
- no strategy is approved.

Sources were checked on 2026-11-15:
- Kotak-Neo/Kotak-Neo `docs/trading-apis.md` and `docs/market-data-apis/websocket.md`;
- kotak-neo-python `docs/functions/orders/place_order.md` and `order_report.md`;
- kotakneo.com, the order and position streaming and static-IP pages, as read on 2026-11-14.

The older Kotak-Neo/Kotak-neo-api-v2 repository is now disabled on GitHub and is no longer a source.

## What Kotak documents, and what it leaves open

| Topic | Documented | Not documented (ask Kotak in writing) |
|---|---|---|
| Place | `POST <baseUrl>/quick/order/rule/ms/place`, form field `jData`.<br>Fields: es, pc, pt (L, MKT, SL, SL-M), rt (DAY or IOC), pr, tp, qt, dq, mp, am, pf, ts, tt. | Nothing open |
| Bracket and cover orders | Discontinued on the Trade APIs from 1 Apr 2026. | Nothing open |
| Modify | `POST /quick/order/vr/modify`: `no` (order number), `tk` (token), validity field `vd`.<br>"Only orders that are not yet executed or completed can be modified." | Nothing open |
| Cancel | `POST /quick/order/cancel`: `on` (order number); `am` and `ts` for after-market orders. | Nothing open |
| Tag | The SDK sends `tag` as `ig`, and it comes back as `GuiOrdId`. | Uniqueness, length, character set, and whether it is always preserved. |
| Order book | Row fields include nOrdNo, ordSt, stat, fldQty, unFldSz, avgPrc, rejRsn, GuiOrdId, updRecvTm. | The complete list of `ordSt` values (only "open" appears in the sample). |
| Validity | DAY and IOC only; GTC, GTD and EOS are not accepted (SDK). | Any multi-day stop, or GTT. |
| Rate limits | HTTP 429 means "too many requests". | Numeric limits. (A kotakneo.com page says 10 orders per second; the API docs say nothing.) |
| Freeze quantity | Not documented | Not mentioned. |
| Session expiry | Not documented | Lifetime. The static-IP page says sessions end before the next trading day. |
| Static IP | Order APIs only (kotakneo.com). | Nothing open |
| Retail algo | The SEBI framework has been mandatory since 1 Apr 2026. Market orders are converted inside a protection band. | The registration path for a personal algorithm. |

**Overnight protection, verified:** a protective stop at Kotak can only be DAY or IOC, so it lapses at the close. No multi-day stop is documented. An overnight CNC position therefore has **no broker-side protection** between the close and the next session's new stop. Until a durable mechanism is verified in writing, **overnight positions are not permitted** for any broker-connected strategy.

## Components to build, in order

The items below describe the remaining connected components and their tests.

1. **Order-update stream** (`broker/kotak/orderstream.py`)
   - Offline reducer implemented and tested. It rejects malformed and unknown states, conflicting duplicate keys, changed order identity and regressions in account reconciliation. Reconnect requires two matching snapshots, independently expected order IDs and expected positions. A dedicated, field-filtered local hash-chained journal can replay simulated frames and always requires fresh reconciliation on restart. No authenticated stream transport or broker routing is implemented by this component.
   - It must:
     - connect to the documented order and position stream, journaled like the market feed;
     - parse every message with `dryrun.stream_message` / `order_event`;
     - de-duplicate on (nOrdNo, updRecvTm) with `orders.apply_update`, so updates are idempotent and an older update arriving late never lowers the filled quantity;
     - treat an unknown `ordSt` as **unknown**: never a fill and never a cancel, and an alert.
   - Test: a scripted fake stream with duplicates, out-of-order and unknown statuses, and a disconnect in the middle of a fill.
2. **Broker order reconciliation**
   - The offline recovery check uses a dedicated hash-chained ledger for submission intents and acknowledgments. It compares a timestamped order snapshot and independently supplied expected and broker positions. Conflicting tags, unmatched fills, stale evidence and position differences return a nonzero exit code.
   - Call `broker.recovery.reserve` before attempting a submission and `record_ack` with the observed result. Run the read-only check with `python -m india_quant.broker.recovery --ledger PATH --snapshot PATH`. The snapshot JSON takes `observed_at` in ISO 8601 with a timezone, normalized `orders` in the `BrokerOrderEvent` schema, and `expected_positions` and `broker_positions` as symbol-to-quantity mappings for the same account and scope.
   - For a read-only Kotak check, run `python -m india_quant.broker.kotak verify-account --ledger PATH --expected-positions PATH` using the dedicated submission ledger for the current IST trading date. Supply a JSON object with independently recorded signed quantities in units, keyed by `segment|trading symbol|product`. Example `{"nse_cm|RELIANCE-EQ|MIS": 3}`. Use `{}` when the expected account activity is flat.
   - The command reads orders, positions and orders again. Kotak's documented `5203 No Data` response counts as an empty report and is still checked against the ledger and expected quantities. The command fails if relevant order data changes between reads, the reads span more than ten seconds, filled order quantities disagree with the position book, or an order or position cannot be reconciled. The position report covers current-session trades. Holdings and overnight positions require separate reconciliation.
   - `python -m india_quant.broker.kotak verify-holdings --expected-holdings PATH` compares two read-only holdings snapshots against independent whole-account cash inventory, including sellable quantity. Example `{"nse_cm|IDEA":{"quantity":35,"sellable_quantity":30}}`. Empty expectations are valid only for independently known empty accounts. The documented holdings success envelope is `data` only; order/position 5203 errors do not mean empty holdings. Alternate/duplicate rows, unsupported instruments, changing quantities and malformed responses fail. The command does not confirm overnight protection, funds, or legal order readiness. See [Kotak holdings API](https://github.com/Kotak-Neo/Kotak-Neo/blob/main/docs/portfolio-and-funds-apis/holdings.md).
   - It must:
     - after every reconnect and every 60 s, fetch the order book and compare each engine order with the order carrying its tag;
     - fall back to symbol, side and quantity while the tag is unverified (`orders.lookup_unknown`).
   - A difference halts new risk until a person resolves it.
3. **Position, funds and holdings reconciliation**
   - It must:
     - compare positions (`dryrun.positions`) and holdings with the paper ledger at start, every 60 s and at the end (`orders.reconcile`);
     - check funds before each entry.
   - A separate read-only funds diagnostic is available: `python -m india_quant.broker.kotak verify-limits --expected-limits PATH`. Supply independently recorded exact decimal strings for `Net`, `NotionalCash`, `CollateralValue`, `MarginUsed`. The command queries consolidated limits twice, refuses changing or malformed balances, and emits reconciliation status without account identifiers or balances. Net available margin may include collateral; this does not establish free cash, validate per-order margin or authorize entries. Real-account confirmation is outstanding. [Kotak limits documentation](https://github.com/Kotak-Neo/Kotak-Neo/blob/main/docs/portfolio-and-funds-apis/limits.md).
   - The funds endpoint path is **not documented**, so this needs Kotak's answer first.
4. **Exchange-side protective exits**
   - The account check reports whether opposite-side, trigger-pending DAY stops have exactly the remaining quantity needed for current-session exposure. It flags excess stops, missing coverage, working exits that could fill alongside the stop, unsupported segments and exposure outside session hours. A flat snapshot can pass without any observed stop. This check covers reported order state and quantity. Trigger levels, exchange behavior and execution during a fast market still require verification.
   - It must:
     - place a DAY SL-M sell (`dryrun.protective_stop`) as soon as an entry fill is confirmed by the stream or the book, never on the place response;
     - flag the position UNPROTECTED (new entries blocked, alert) until the stop shows as working in the book.
5. **Partial-fill stop adjustment**
   - It must:
     - resize the stop to the filled quantity with each fill update: a modify with `tk`, never a cancel-and-replace that leaves a gap;
     - on a failed modify, keep the old stop working, mark the position unprotected for the excess, and alert.
6. **Kill-switch cancellation at Kotak**
   - When the engine's kill switch trips, it must:
     - cancel every working entry at Kotak;
     - keep every protective stop working;
     - confirm from the order book that each cancel took effect.
7. **Session-expiry handling**
   - On a 401 / 403 or a feed 1120, the session is invalid (`KotakSession.invalidate`). New risk stops at once, and the alert asks for a new login.
   - Working broker-side stops stay at Kotak, because they live at the exchange.
   - A new login must reconcile before anything else.
8. **Network-failure handling**
   - A timeout, 5xx or dropped connection on place is **UNKNOWN** (`dryrun.parse_ack`).
   - An order-book lookup can recover a unique matching order. An empty snapshot, conflicting matches, or a missing book blocks a resend and requires reconciliation.
   - **Never a blind retry.**
9. **Overnight CNC protection**
   - Not permitted until Kotak documents a multi-day stop or GTT for the Trade API, in writing.
   - Until then, broker-connected strategies are MIS only and flat by 15:15.
10. **Static IP and SEBI retail-algo registration**
    - Order APIs need a whitelisted static IP and a session created from it.
    - The SEBI framework requires the algorithm to be registered through the broker.
    - Both are prerequisites outside this repository.

## Gates before any real order

All of these must hold:
- [ ] Every component above is implemented, with the tests listed, plus a crash matrix over the broker path.
- [ ] Kotak's written answers to the open questions in the table (also listed in docs/KOTAK_LIVE_SESSION_RUNBOOK.md §5).
- [ ] At least 20 COMPLETE live paper sessions (`python -m india_quant.intraday session-report`), with live-vs-replay determinism every day.
- [ ] A strategy approved under the criteria in docs/INTRADAY.md, on independent evidence.
- [ ] A person changes `LIVE_TRADING_ENABLED`, in a reviewed commit. No code path changes it.
