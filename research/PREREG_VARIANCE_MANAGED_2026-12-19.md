# Variance-managed NIFTYBEES

Exploratory hypothesis. Reducing equity exposure after high realised variance
may improve risk-adjusted returns relative to a static equity/cash allocation.
Motivation comes from Moreira and Muir, Volatility Managed Portfolios,
https://www.nber.org/papers/w22208 . Their findings do not establish an
implementable edge in India.

Evaluate only 1 July 2020 through 31 October 2025. Use the previous 21 daily
close-to-close log returns, annualised with 252 sessions. At the first session
of each month, set the account equity weight to 17.5% times the smaller of one
and (15% / realised annualised volatility) squared. Use 17.5% for zero
variance. Size with the prior close and prior marked equity, execute at the
next open with 5 basis points adverse slippage and dated cash-delivery fees.
Use whole units, no borrowing, zero cash interest and no dividend income.
Reduce orders remain allowed after a 17% peak-to-trough account drawdown;
new risk pauses after that threshold or a 2% daily account loss.

Compare with a static 17.5% NIFTYBEES allocation purchased at the first
open with the same fees and slippage. Mark both at the last close. Report
return, volatility, drawdown, fees and turnover. No parameter search or
holdout inspection. This is an exploratory simulation, with no approval
or live execution implied.
