# Alternative portfolio hypotheses

Two exploratory hypotheses were implemented and tested on the development window, 1 July 2020 through 31 October 2025. No holdout was opened.

| Account | Return | Max drawdown | Fees |
| --- | ---: | ---: | ---: |
| Nifty index trend | 14.60% | 4.74% | ₹906.43 |
| Equity and gold rotation | 15.58% | 4.81% | ₹467.00 |
| Matched NIFTYBEES buy-and-hold | 28.26% | 5.44% | ₹20.77 |

Each starts with ₹100,000. Entries allocate up to 17.5% of account equity, with whole ETF units. Cash earns zero in the model. The tests include 5 basis points of adverse slippage per side and use the existing equity-delivery fee schedule as an ETF cost proxy. Fees shown exclude slippage, which is embedded in fill prices. Open positions are marked at the final close.

The trend test uses the preceding Nifty 50 close and its 200-session average. The rotation test ranks the prior 252-session price returns of NIFTYBEES and GOLDBEES monthly, with cash when both are nonpositive. Switching sells first and waits until a later session to buy. Both models pause new entries after the specified daily loss or account drawdown.

Both variants reduced maximum drawdown in this sample and substantially lagged the matched passive account. Neither is approved for paper or live deployment. The research assumes opening fills, uses proxy charges and does not model order-book liquidity or taxes on realized gains.

## Reproduce

- `python -m india_quant.research.index_trend --root ../qdata --output research/reports/index_trend_2026-12-17.json`
- `python -m india_quant.research.dual_momentum --root ../qdata --output research/reports/dual_momentum_2026-12-17.json`

The hypotheses and assumptions were recorded before these runs in the two PREREG files. The trial register includes both experiments.
