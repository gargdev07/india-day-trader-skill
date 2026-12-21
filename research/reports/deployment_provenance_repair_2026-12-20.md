# Deployment provenance and account reconciliation - 20 December 2026

## Completed

- Added independently reconstructed opening quote evidence, exact raw frame and metadata commitments, and retained normalized-file SHA-256 checks. The daily coordinator refuses to resume from previously invalid source evidence. Old observations without raw proof do not qualify as prospective evidence.
- Re-decoded a real retained 20 November recorder session: 1,105 eligible opening cash quotes matched the normalized journal. Tests reject altered normalized prices (even when rehashed) and omitted qualified quotes. This verifies local consistency, not exchange-signed provenance or actual exchange fills.
- Added release-only capture-day sector proof: the retrieved snapshot must be from the capture session, available as of capture, and match every selected security's industry. The latest local sector file was 23 November; its age cannot be inferred away. The same-day requirement is deliberately conservative and may prevent qualification while data is unavailable.
- Moved historical candle quality functions out of the broker package, restoring the research/feed architectural boundary; moved the raw decode adapter into the intraday layer. Existing quality API remains available to the recorder.
- Implemented independent holdings checks on the documented Kotak read-only GET endpoint. Two authenticated reads must agree within ten seconds, and total and sellable units must match a separately maintained whole-account expectation. Empty success is distinguished from API errors, ambiguous alternate securities and duplicate rows fail closed. Tests use mock responses; real holdings have not been verified. The local overnight prohibition remains enforced and a holdings match cannot certify durable protection. Docs: https://github.com/Kotak-Neo/Kotak-Neo/blob/main/docs/portfolio-and-funds-apis/holdings.md

## Verification

89 focused tests passed (including holdings, raw quote reconstruction, candle quality, architectural guard, afternoon strategy, readiness, coordinator, target book and approval). The full regression run was started before these repairs; its outcome is separately recorded when available.

The latest validated and adjusted cash data remain through 17 December. The attempted 18 December archive header check failed local DNS resolution; no bulk historical downloads occurred. All three monthly candidates remain not ready on the actual qdata assessment. See `readiness_recheck_2026-12-20.json` for per-gate results. No verified January calendar, prospective captures/observations, approved portfolio edge, verified broker order route, real holdings reconciliation or durable overnight protection exists. No live order was placed and no risk or holdout gate was relaxed.

Final targeted rerun after making the new gates explicit: 48 overlapping tests passed. The broad suite, started before the fixes, was still running above 72% at the last check; it had reported one failure before the architecture repair. The relevant architectural guard now passes in both focused reruns. Do not represent this as a completed clean full-suite run.
