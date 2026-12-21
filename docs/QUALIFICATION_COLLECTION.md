# Independent intraday qualification collection

The amended prospective window runs from 22 December 2026 through 30 June 2027. The monitor does not change the
frozen experiment, permit orders, or treat a data-collection pass as a strategy pass.

## Daily workflow (IST)

1. The existing record-only supervisor includes the eight frozen symbols and Nifty 50 during the window.
2. Publish NSE daily reference data using the existing daily job. The nightly Kotak history job can now select the
   same session after recorder cutoff, provided the official reference has been published.
3. If only qualification data needs refreshing, use `python -m india_quant.broker.kotak nightly --qualification-only`.
   It fetches five-minute candles for eight stocks and Nifty 50 only, incrementally from the prospective start.
   To repair a known gap, add `--refetch --from YYYY-MM-DD --date YYYY-MM-DD` to bound the repair window.
   The job requires a stored access token for unattended execution; it will not prompt in a noninteractive console.
4. At 00:45, `python -m india_quant.ops qualification` checks frozen input hashes and the freshness of local
   sources, then runs the frozen offline evaluator if the data is available. Its mutable operational status lives
   outside Git in `../ops/qualification_status.json`, displayed in Release readiness. The scheduled task is included
   in `scripts/install_scheduled_tasks.ps1`; that installer also installs the existing paper and data tasks.

The monitor does not write an immutable dated report while a source is stale. Once a dated report exists, it is
never overwritten. Candle metadata checks freshness only; the frozen evaluator checks actual per-session coverage,
quarantine, execution-window completeness, performance and costs. A report can be available without passing any
strategy. Independent review and forward-paper verification remain required separately.
