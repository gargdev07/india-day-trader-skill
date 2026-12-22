# Independent intraday qualification collection

The amended prospective window runs from 22 December 2026 through 30 June 2027. The monitor does not change the
frozen experiment, permit orders, or treat a data-collection pass as a strategy pass.

## Daily workflow (IST)

1. The existing record-only supervisor includes the eight frozen symbols and Nifty 50 during the window.
2. Publish NSE daily reference data using the existing daily job. The targeted Kotak history job independently selects the
   latest verified regular session after recorder cutoff, even if the official reference is delayed. Collection is not qualification.
3. The scheduled-task installer now selects `python -m india_quant.broker.kotak nightly --qualification-only` by default.
   It fetches five-minute candles for eight stocks and Nifty 50 only, incrementally from the prospective start,
   including earlier missing or duplicate-slot sessions. Complete sessions are not fetched again.
   The broader liquid100 nightly command remains available manually. Raw collection reports show slot gaps and pending quality dates;
   when official references arrive, existing prospective candles are rechecked without downloading them again.
   To repair a known gap, add `--refetch --from YYYY-MM-DD --date YYYY-MM-DD` to bound the repair window.
   The job requires a stored access token for unattended execution; it will not prompt in a noninteractive console.
4. At 00:45, `python -m india_quant.ops qualification` checks frozen input hashes and the freshness of local
   sources and the exact 72-slot coverage per session, then runs the frozen offline evaluator if the data is available.
   The existing daily CLI also calls the monitor as a fallback after a successful or degraded publication run, with
   `--no-qualification` available for maintenance. A locked or failed daily run does not launch coordination or audits.
   Its mutable operational status lives
   outside Git in `../ops/qualification_status.json`, displayed in Release readiness. The scheduled task is included
   in `scripts/install_scheduled_tasks.ps1`; that installer also installs the existing paper and data tasks.

The monitor does not write an immutable dated report while a source is stale. Once a dated report exists, it is
never overwritten. Candle metadata checks freshness only; the frozen evaluator checks actual per-session coverage,
quarantine, execution-window completeness, performance and costs. A report can be available without passing any
strategy. Independent review and forward-paper verification remain required separately.

## Recover missing official daily files without bulk downloading

`python -m india_quant.ops reference-repair` lists only recent CM/FO reports between the published watermark and
the latest completed session, including corrupt or missing payloads. `--import-dir PATH` scans the selected local
folder for only those reports, validates the exchange ZIP's date and contents, and refuses conflicting copies.
An intact cached file is never imported again. After all listed reports are intact, run the existing cache-only
publication job: `python -m india_quant.live daily --root ../qdata --refresh-from-cache --no-target-shadow`.
The repair command never downloads data, advances a watermark, starts a session or places orders.

As of 22 December 2026 the official NSE capital-market circular CMTR/78111 provides the 2027 cash session calendar. The 29 October Muhurat session has unannounced hours; the 2027 F&O holiday circular is not independently verified. These are distinct calendar checks. After the final cash close, the monitor displays the newly completed session and reference gaps immediately, but its frozen evaluator still uses only sessions strictly before the as-of date. This avoids silently treating the first completed session as absent or altering the prospective evidence cutoff.
