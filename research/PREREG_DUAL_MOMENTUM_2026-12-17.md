# Equity and gold rotation

Exploratory hypothesis. Relative 12-month price strength across NIFTYBEES and GOLDBEES, with cash when both trailing returns are nonpositive, may improve diversification.

Use the development window 1 July 2020 through 31 October 2025. On the first session of each month, rank the two ETFs by the return from the last completed close to 252 sessions earlier. Select the strongest positive return, otherwise cash. Trade at the next available opening observation after the decision. When switching, sell first and wait until the next session to buy. Allocate up to 17.5% of account equity at entry. Hold unchanged between switches.

Apply the equity-delivery cost schedule as an ETF cost proxy and 5 basis points of adverse slippage per side. Mark daily, with zero cash interest. Compare with a 17.5% NIFTYBEES buy-and-hold account using the same costs. Retain the 2% daily loss entry pause and 17% account drawdown entry pause. No parameter search or holdout inspection.

Warm-up prices before 19 December 2019 are divided by the published split ratios. NIFTYBEES split 10 for 1 and GOLDBEES split 100 for 1. Sources are [NSE circular CML42873](https://archives.nseindia.com/content/circulars/CML42873.pdf) and [NSE GOLDBEES actions](https://www.nseindia.in/get-quote/equity/GOLDBEES/Nippon-India-Gold-Bees). The split predates the evaluation window.
