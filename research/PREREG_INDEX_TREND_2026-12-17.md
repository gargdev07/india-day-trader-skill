# Index trend experiment

Exploratory hypothesis. A long-only NIFTYBEES position held when the prior Nifty 50 close exceeds its trailing 200-session average may reduce drawdown relative to buy-and-hold. The test may sacrifice return.

Use the development window from 1 July 2020 to 31 October 2025. Trade at the next session's open, with 5 basis points of adverse slippage per side and the dated cash delivery cost schedule. Allocate at most 17.5% of account equity at entry, using whole units, with zero interest on cash. Hold until the signal changes. Compare with a buy-and-hold ETF account starting with the same allocation and costs. Mark both daily.

No parameter search or holdout inspection. Evaluate return, drawdown, turnover and costs. This is a research simulation and does not establish live execution readiness.

Use the existing equity-delivery cost schedule as a conservative proxy for ETF charges. Record this limitation. Both accounts mark remaining units at the final close. The trend account pauses new entries after a 17% account drawdown or a 2% daily loss. Exits remain allowed. These checks use completed closes.
