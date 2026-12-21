# Closing cash evidence repair - 20 December 2026

- Monthly observer binds prior and current validated cash archive SHA-256 digests before loading the bars, checks them again after reading, and includes them in the source event. Strict evidence is recorded when the raw recorder is supplied. Legacy diagnostic observations cannot qualify for release.
- Readiness independently verifies the committed files and reconstructs equity as ledger cash plus positive whole-unit CNC holdings at validated official closing prices. It also verifies the exact held marks, cash, total costs, realized net on the day, and no working orders. Invalid, missing or altered sources disqualify sessions. The coordinator now audits closing evidence and blocks automatic resume on a valuation integrity issue.
- Local archive check on 16 and 17 December reconciled 3,016 cash symbols and a synthetic example inventory against retained closing marks. This is not a broker check or historical prospective observation.
- A regression fixture first reconciles a simulated opening fill and close using committed cash archive files and then demonstrates that changing the closing archive removes the session from qualifying evidence. Raw binary decoding remains tested separately.
- Focused regression: 43 passed, followed by 27 overlapping tests including the integrated closing commitment fixture. Broad clean full-suite outcome not established.
- All three candidates remain not ready in `readiness_with_closing_proof_2026-12-20.json`, with zero prospective observed sessions. No strategy promotion, holdout access, account login, order or historical download occurred.

Final combined regression: 117 passed in 28.96 seconds across target shadow, readiness, coordinator, quote provenance, Kotak account, architecture, repository rules and portfolio robustness. This is a targeted suite, not the entire repository.
