# Operations dashboard upgrade  -  20 December 2026

Decision: keep the local operations terminal as the primary interface; retain the older Streamlit research viewer for optional historical analysis, not release authority.

Launch from the repository: `python -m india_quant.ops dashboard --port 8765`. Local URL: http://127.0.0.1:8765.

The primary release view separates operational status from research approval. Exact registered versions are matched to the experiment-chain fingerprint, current engine and protocol; older runs are explicitly historical. Each monthly candidate has a read-only gate audit. The Strategy Centre distinguishes monthly paper shadow from intraday and daily shadow, and missing paper observations are not treated as qualifying or zero P&L. The dated development diagnostics include the portfolio benchmark and revised intraday results.

Actual local audit: 540 experiment records, 51 registered versions, 39 rejected, 9 unreviewed versions and 3 monthly paper-active versions. None of the three is live-ready. The confirmatory gap-and-go test E00354 failed. The portfolio candidates' dated development diagnostics did not establish an independently validated edge relative to the benchmark. No strategy was promoted or newly backtested during the UI upgrade.

Verification: the API integration and initial targeted regression set passed 31 checks. The real release/strategy UI functions rendered using actual data in a Node DOM stub, and JavaScript syntax passed. Full browser visual verification was not possible in the sandbox, which could not connect to the separately launched local terminal. The initial broader regression set had 74 passes and one obsolete ten-page assertion after adding page eleven; the assertion was updated to verify the expanded navigation. All nine focused page/release tests then passed, including the new monthly detail isolation test.

The existing live lock remains in place. No broker calls, orders, or new data downloads were made during this upgrade. Fresh market history, prospective paper observations, independent portfolio evidence and actual broker protections remain unresolved; see `docs/MONTHLY_LIVE_READINESS.md`.
