# Engine 6 chronology repairs

The November 2026 experiment records are historical results from earlier code. Engine 6 changes the timing of conditional momentum exits and the information available to annual variant selection. A fresh holdout requires a passing validation recorded for the current engine, protocol and strategy fingerprint. It does not reopen a previously used holdout.

## Replay rules

- Monthly momentum uses the first session's completed bar to rank. A removal can execute at the first available open after that session. Other monthly strategies can still use an unconditional exit scheduled in advance.
- Walk-forward training counts completed outcomes before 1 January. It excludes synthetic end marks. If no variant has 30 eligible trades, the frozen base is used. Each result records the training counts.
- The cash replay uses preceding closes for open positions during morning admission and fill prices for positions already entered that morning. Today's close first enters closing valuation. Whole-share targets respect per-position, order-value and quantity limits. Each sleeve pays actual modelled charges out of available cash.
- A record marked `data ended` remains open in the cash replay. An explicit evaluation window counts idle sessions and supports a cash-only comparison.
- `python -m india_quant.research.mom2_forward` generates a retrospective report in `research/MOMENTUM_V2_REPLAY.md` and engine-versioned JSON under `research/forward/`. The original November forward report is historical. The replay does not count as decisions captured prospectively.

## First corrected development replay

The local snapshot was replayed from 1 July 2020 through 31 October 2025. Each frozen base variant generated its own trade list. The account replay applied price protection and the configured portfolio limits to a ₹70,000 sleeve of the ₹100,000 paper account. Each strategy was evaluated independently. It used the existing default research cost schedule.

| Momentum variant | Trades offered | Entries accepted | Open at end | Mean trade net R | Sleeve CAGR | Sleeve max drawdown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Plain | 326 | 152 | 9 | 1.2980 | 16.48% | 12.72% |
| High52 | 708 | 264 | 5 | 0.2405 | 6.43% | 12.31% |
| Low volatility | 346 | 173 | 7 | 1.0366 | 11.01% | 14.11% |
| Residual | 855 | 304 | 5 | 0.1763 | 5.43% | 9.76% |

The NIFTYBEES price series returned 19.80% annualised over available sessions in the development window. This is a price comparison before ETF transaction costs, without matching risk. The sleeve curve excludes idle capital outside that sleeve. The account replay begins with simulated trades, so it cannot test unfilled target decisions or restore names filtered out earlier. Treat the results as diagnostic development evidence.

149 targeted regression tests passed.

## Evidence required next

The cash replay still resizes previously simulated trades. Build a portfolio from timestamped targets and actual order outcomes to reconcile the research and paper paths. That work must address ranked allocation, capital reserved against unsettled exits, partial fills, stale quotes, corporate actions and consistency between raw tradable prices and adjusted features. Reconstructing a trade's historical intent does not establish when a live decision was made.

The existing development grid measures trade returns. A pass is diagnostic. It is distinct from a fixed-window portfolio comparison, new holdout evidence and prospective paper performance. Continue to report unknown or unavailable outcomes explicitly.
