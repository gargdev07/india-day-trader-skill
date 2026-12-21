# Monthly cash release evidence

Run this from the repository using the existing market-data root.

```powershell
python -m india_quant.live.readiness mom2_plain --root ../qdata
```

The command exits nonzero when a requirement fails. It checks the strategy status, linked validation and holdout evidence, the latest completed cash session, the next monthly calendar entry, and the shadow ledger. Shadow evidence counts only dated quote sessions after a captured decision with a closing valuation. It checks that the ledger has no interrupted batches, unpriced observations, working orders, or outstanding strategy suspension. Twenty observed sessions is the existing project minimum for operational practice. Reaching it does not establish profitability.

For release evidence, each counted observation must retain the exact raw frames, raw metadata and normalized journal file set and their committed SHA-256 digests. The verifier independently decodes the eligible opening quotes from the raw frames and compares them with the normalized journal. For manual shadow observations supply `--raw-root` alongside the normalized `--quotes`; the daily coordinator supplies it automatically. Old observations without this proof remain historical diagnostics, not release evidence. Each capture also needs a same-session sector-reference snapshot, retrieved by capture time, with point-in-time digest and matching industry labels for every selected symbol. Missing or stale sources fail release rather than being assumed correct.

Each qualifying observation also commits SHA-256 digests of both the previous and current validated cash archives. The release audit checks the exact retained bytes and independently recomputes closing NAV from ledger cash, whole-unit CNC holdings and official closing prices. It verifies cash, marks, realized net for the session, total costs and the absence of working orders. Missing or mismatched evidence disqualifies the observation; the coordinator blocks automatic continuation after a closing valuation integrity failure. Historical ledgers without the archive commitment do not qualify. The check is local evidence consistency, not exchange-signed provenance or actual broker reconciliation.

## Operations terminal

Start the primary local dashboard with `python -m india_quant.ops dashboard --port 8765` and open http://127.0.0.1:8765. The INDIA QUANT Command desk links to Release readiness and Strategy Centre. Release readiness displays candidate audits, version-specific experiment evidence, current-engine failed gate counts, and dated development diagnostics. A later failed validation or development revision blocks use of an older holdout pass. The dashboard kill switch is scoped to the three existing paper engines; it is not connected to the isolated monthly shadow coordinator. This audit view does not grant approval. The separate monthly entry pause blocks new simulated BUY orders without interfering with exits; manually paused sessions are excluded from qualifying evidence.

## What remains open

- The 18 December offline refresh reaches the 17 December session for cash, exit series, futures, options and both indices. ARCOTECH is excluded from adjusted cash research pending split verification. The run is degraded and records this exclusion. The repository still needs a verified January 2027 calendar before the next monthly capture.
- From 7 December, a regular cash closing auction finishes confirming trades at 15:45 IST. Capture uses the final cash close, and the recorder defaults to 15:50 IST. The derivatives chain recorder runs through 15:45 IST for coverage. Individual expiring index derivatives can stop trading earlier. See [NSE's go-live circular](https://nsearchives.nseindia.in/content/circulars/CMTR77754.pdf) and [session timings](https://www.nseindia.in/static/products-services/closing-auction-session).
- The current monthly candidates have no qualifying portfolio holdout and no completed prospective cycle. The July–October development results are recorded in [Monthly target book](MONTHLY_TARGET_BOOK.md). Use genuinely unseen evidence for a future release. Re-evaluating dates inspected during development does not turn them into a holdout.
- The Kotak login and read-only API connection have been confirmed. In the tested session, both order and position reports returned Kotak's documented `5203 No Data` response. The read-only reconciliation accepts that as empty only when the expected activity is also empty. A read-only holdings reconciliation command now exists, but has not been verified against the real account. A verified order router and durable overnight protection remain release requirements. The new limits reconciliation is a read-only diagnostic; fresh cash-only buying power and actual account funding have not been verified. See [Broker safety spec](BROKER_SAFETY_SPEC.md) for check inputs and scope.
- Kotak requires a whitelisted static IP for order placement, modification and cancellation, and a session created from that same IP. See [Kotak's official API instructions](https://www.kotakneo.com/platform/kotak-neo-trade-api/static-ip-details/) and [SEBI's implementation circular](https://www.sebi.gov.in/legal/circulars/sep-2025/extension-of-timeline-for-implementation-of-sebi-circular-dated-february-04-2025-on-safer-participation-of-retail-investors-in-algorithmic-trading-_96979.html). This read-only command does not verify an account or submit a trade.

The live route and portfolio evidence are explicit release blockers in this build. The readiness report does not grant authorisation or change the live-trading lock.

An offline refresh may explicitly quarantine symbols without a cached split answer:

```powershell
python -m india_quant.live daily --root ../qdata --refresh-from-cache --quarantine-unresolved
```

This excludes their entire adjusted cash history. The default refresh remains strict. Restore the symbols only after obtaining verified split coverage and rebuilding. Review affected research evidence after any dataset change.
