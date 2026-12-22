# Market-relative validation and window difficulty

Run `python -m india_quant.ops market-audit` from the repository. It reads the hash-verified existing experiment chain, cached historical index prices and recorded portfolio diagnostics. It writes `../ops/market_context.json`, surfaced in Release readiness. It never opens a new holdout, changes a verdict, or submits orders. The development cut is the locked protocol's 2025-10-31 end.

## What the current gates actually measure

The protocol tests net R per trade, not an arbitrary minimum percentage portfolio return. Development checks minimum trades, positive expectancy and profit factor; validation adds clustered uncertainty, cost and slippage stresses, anchored walk-forward tests, parameter stability, concentration and (for older registered versions) PBO. Holdout and forward evidence remain separate. A positive excess return can coexist with a losing absolute return; neither metric alone establishes a useful trading strategy.

## Window difficulty and fair comparators

The audit displays annual and quarterly index price return, annualized volatility, peak-to-trough drawdown, fraction of positive sessions and directional efficiency (absolute cumulative log return divided by total absolute daily log returns). These measure different conditions rather than imposing a universal difficulty score. Annual strategy fold R is contextual, not directly comparable to percent market return. Selected OOS exit-year results and base signal-year results are explicitly distinguished.

Portfolio attribution uses the same observed NAV endpoints as the market price index and a gross, prior-close exposure-weighted index proxy. Missing intermediate index dates withhold the exposure proxy. The three existing costed ETF comparison reports are also summarized. None includes a verified total-return dividend series; do not call the gross proxy investable alpha.

For a **new preregistered experiment**, specify the comparator before seeing results: long-only equity portfolios should include an investable broad or universe-matched ETF total-return baseline (net costs) and a cash comparator; low-exposure portfolios should additionally report matched exposure and volatility. Intraday strategies should compare with a same-universe, same-time, same-direction opportunity control including realistic costs and cash, rather than a full-session Nifty buy-and-hold alone. Directional futures should include the matching underlying and collateral/cash accounting; hedged or options strategies need risk/margin/exposure-matched controls and tail-loss analysis. Do not select whichever comparator makes a result appear strongest after the fact.

Keep absolute profitability, risk and execution validity, relative performance and uncertainty separate. The audit is not a revised promotion protocol. New hypotheses prompted by these development observations must be frozen before independent data are examined, with coverage across multiple regimes and time windows, no reuse of a consumed holdout, and forward paper validation. The existing independent intraday lock remains intact.

## Frozen five-candidate observation

Run `python -m india_quant.ops pbo-audit` to verify the five recorded development trade artifact hashes, exact versions, protocol, chronology and ledger anchor. This publishes `../ops/pbo_context.json` and includes same holding-date Nifty 50 price attribution for each trade and signal year. Compare net trade return with the gross index entry-session-open to exit-session-close return; unmatched trades remain separate. This is an equal-weight overlapping-trade diagnostic, not portfolio alpha or independent approval. The separate preregistered costed account replay remains necessary for portfolio conclusions.

The dashboard reports expected completed prospective sessions, captured markers and gaps from the original December 21 freeze. A missing session is not a zero-signal session. Reference deficits can be listed with `python -m india_quant.ops reference-repair --include-closed-today`; the default still excludes the as-of session for morning preflight. No future or unverified session is imported.

The full portfolio replay has an explicit input-integrity gate: both trade endpoints must occur on the observed session calendar, holding-session marks must be positive and finite, and no duplicate or unsorted dates are accepted. Withhold a candidate for missing coverage rather than silently using a stale price. The simulated offered trades must reconcile to closed, refused and still-open trades; daily equity dates and final NAV must reconcile to cash and marked holdings. These are replay integrity checks, not relaxed strategy performance gates. The historical five-candidate account replay remains separate from the already generated trade-level attribution.
