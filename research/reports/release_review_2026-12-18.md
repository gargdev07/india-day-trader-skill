# Release review, 18 December 2026

## Data and calendar

The local validated and adjusted cash datasets end on 17 December. The NSE
fetch for 18 December failed at DNS resolution. No 18 December files were
available locally. The official NSE report page is
https://nseindia.in/all-reports. Import and rebuild only after obtaining the
official files and validating their dates and segments.

The NSE holiday page at
https://www.nseindia.com/resources/exchange-communication-holidays was checked.
No official 2027 capital-market holiday circular could be verified. The
calendar remains unchanged until an official source is available.

## Development-only portfolio replay

The current engine was rerun on 1 July 2020 through 31 October 2025 using
modelled opening fills, public-event guard profile 4, monthly streak controls
and a diagnostic 2.5% position cap. These are previously inspected development
dates. The replay is not production-equivalent and cannot qualify a holdout.

| Candidate | Return | Max drawdown | Modelled costs |
| --- | ---: | ---: | ---: |
| mom2_plain | 12.00% | 3.12% | ₹791.21 |
| mom2_high52 | 4.46% | 3.98% | ₹3,269.06 |
| mom2_lowvol | 8.69% | 3.51% | ₹549.98 |
| Price ETF / cash comparator | 28.37% | 5.45% | Not modelled |

A separate development-only comparator now includes dated Zerodha delivery
charges and 5 basis points of slippage on each side. At a 17.5% initial ETF
allocation it returned 28.15%, with 5.44% maximum drawdown and ₹83.51 in fees.
Run `python -m india_quant.research.costed_benchmark --root ../qdata --start
2020-07-01 --end 2025-10-31` to reproduce it.

On 19 December an additional costed, in-sample volatility comparison was run.
The matching weights use the same development period's realised volatility,
so this is a sensitivity check and cannot qualify a holdout.

| Candidate | Strategy return | Volatility-matched ETF/cash return |
| --- | ---: | ---: |
| mom2_plain | 12.00% | 15.23% |
| mom2_high52 | 4.46% | 11.83% |
| mom2_lowvol | 8.69% | 13.08% |

See [the diagnostic results](volatility_matched_diagnostic_2026-12-19.json).
The ETF comparator excludes dividends and uses assumed slippage. A
pre-specified out-of-sample comparison remains outstanding.

The 19 December ETF allocation experiment also provides a monthly-rebalanced
17.5% equity ETF/cash comparator on exactly these development dates (opening
execution based on a prior close, integer units, dated fees and assumed
slippage). It returned 18.94%, Sharpe 1.45 and drawdown 2.99%; with 20 bps
slippage and doubled fees it returned 18.23%. All three momentum accounts
remain behind both return figures, and their base Sharpe ratios (1.06, 0.52,
0.90) and maximum drawdowns (3.12%, 3.98%, 3.51%) also trail the base
comparator. This is a secondary development diagnostic, not a perfectly
matched execution or risk test: ETF exposure is rebalanced monthly rather
than tracking actual daily stock exposure, and its risk controls differ.
See `etf_risk_balance_2026-12-19.json` (equity control).

## Paper and live release

All three readiness checks failed on data freshness, verified next-month
calendar, passing linked holdout, portfolio edge, prospective observations,
live lock and broker route. There are zero qualifying observed sessions.
No new paper capture was made. Capture requires the verified first cash
session of the month and completed data for that session. The minimum
20 observed sessions cannot be backfilled using historical replay.

Live execution remains disabled. No real orders were submitted.
