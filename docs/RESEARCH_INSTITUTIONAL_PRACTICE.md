# What professional systematic traders do, and what INDIA QUANT adopts (16 November 2026)

This is a reading of the public record: published research and regulator data. No firm publishes its live signals, so
nothing here is "the strategy of a big firm". What is public, and consistent across sources, is their **process**.
That is what can be adopted honestly.

## What the evidence says about our own results

- **Most retail intraday trading loses money.** SEBI's July 2024 study found that 71 % of individual intraday traders
  in the equity cash segment made a net loss in FY 2022-23, rising to 80 % for those making more than 500 trades a
  year. Loss-makers spent a further 57 % of their losses on trading costs.
- **Our intraday backtest shows the same thing.** On 2 years of Kotak 5-minute bars, six of our seven intraday
  strategies were near zero before costs and clearly negative after them
  (`docs/completion/INTRADAY_KOTAK_BACKTEST_2026-11-16.md`). These were simple, widely known long-only breakout and
  VWAP rules on liquid stocks. That is the expected result for such rules, not a bug.
- **The conclusion.** An edge has to be large enough to survive costs, and it has to be tested so that it cannot be an
  accident of selection. That is why the protocol's gates stay where they are.

## Practices adopted (already in the engine)

| Professional practice | Where it is in INDIA QUANT |
|---|---|
| Pre-registration; out-of-sample and holdout testing; a correction for trying many variants (PBO / CSCV, Bailey et al. 2014) | The frozen protocol (v21), the hash-chained experiment registry, and the one-time holdout |
| Costs and slippage in every backtest, and stress at 2× costs | `india_quant.costs`, the stress gate |
| Point-in-time universes (no survivorship or hindsight) | `liquid_universe`; the gap_and_go pre-registration's `liquid100_pit` |
| Fixed-fractional risk sizing with hard position and exposure limits | `risk.engine.size_by_risk`, `capped_qty`, the exposure limits |
| A kill switch, fail-closed dependencies, and reconciliation after every session | `engine.kill`, the news gate, the session report, the supervisor |
| Shadow / paper trading before any capital | The three shadow books; the activation gate |
| Monitoring measured health, not process existence | `ops.supervisor.assess`, the dashboard |

## Practices worth adding next (each needs its own pre-registered test)

1. **Volatility targeting at the portfolio level.** Scale total exposure so that forecast portfolio volatility stays
   near a target (Moreira & Muir 2017; standard at managed-futures funds). It usually improves risk-adjusted return
   and cuts drawdowns. It changes sizing, not signals.
2. **Intraday market momentum on the index.** The first half-hour's return predicts the last half-hour's (Gao, Han,
   Li & Zhou 2018, US ETFs; Li, Sakkas & Urquhart 2022: significant in 12 of 16 developed markets, stronger when
   volatility is high). No India study was found, so this is a hypothesis for Nifty futures, not a known edge.
   It needs one trade a day on one instrument, so costs are small relative to our stock-level strategies.
3. **Both directions.** Every strategy we have is long-only. Professional books are long/short or hedged. A short
   side (index futures, or a hedge on the daily book) would remove the dependence on a rising market that explains
   most of the daily shadow book's profit this month.
4. **Combining weak signals.** Firms rarely trade one rule; they combine many weak, lowly correlated signals. Our
   cross-sectional factors (momentum, low volatility, residual momentum) could be tested as one composite score
   instead of separately.
5. **Execution-aware entries.** Institutions enter with limit orders and participation caps instead of market
   orders. Our intraday strategies pay the full spread and slippage on every entry; a limit-entry variant is a
   testable change in cost, not in signal.

## What will not be done

- No copying of an unverifiable "institutional strategy" from the internet.
- No tuning of an existing pre-registered strategy on data it has already seen.
- No new strategy runs before its pre-registration is committed.

Sources:
- SEBI, study of individual intraday traders in the equity cash segment (July 2024):
  https://www.sebi.gov.in/media-and-notifications/press-releases/jul-2024/sebi-study-finds-that-7-out-of-10-individual-intraday-traders-in-equity-cash-segment-make-losses_84948.html
- Gao, Han, Li, Zhou, "Market intraday momentum": https://www3.nd.edu/~zda/intramom.pdf
- Summary of Li, Sakkas, Urquhart (2022) and the US result:
  https://alphaarchitect.com/2014/08/attention-prop-traders-the-first-half-hour-of-trading-predicts-the-last-half-hour/
