# Strategy and execution repair  -  20 December 2026

## Fixed momentum revision

The preregistered individual trend filter retained the existing volatility-adjusted 12-minus-1 ranking, required a positive score and a close above the 200-session moving average, and used the prior account risk controls. The original development replay returned +8.69%, Sharpe 0.90, maximum drawdown 3.51%, 58 fills. Every result and the suspension date matched the old unfiltered account. The stricter candidate did not improve it, so its exploratory screen failed. Its report is preserved (`momentum_trend_filter_2026-12-20.json`). A subsequent full-session rerun, using the corrected account calendar and corrected baseline, also returned 8.69%, Sharpe 0.90, maximum drawdown 3.51% and failed all three edge checks (complete coverage passed). See `momentum_trend_filter_corrected_2026-12-20.json`. No holdout or registered status changed.

## Historical account calendar correction

Validated cash archives and ETF bars cover 1,328 dates in the development window, while the secondary index history covers 1,323. The five missing cash sessions are 2020-11-14, 2023-11-12, 2024-01-20, 2024-03-02 and 2024-05-18. The account replay now takes the union of archive and signal dates (and reports missing files), marking positions and reconciling actions on every date. Signal decisions retain the frozen index calendar; this avoids changing the selection definition during an accounting correction. Historical opening times remain modeled, including special sessions. No runtime calendar was modified.

## Corrected LowVol account attribution

The corrected baseline replay covered all 1,328 sessions. Return remained 8.69%, volatility changed slightly (1.78% to 1.77%), and the strategy was suspended after four losing months on 1 November 2021. It remained suspended on 994 sessions. The lagged exposure comparator targets the prior marked account's stock-value fraction, uses prior ETF close for whole-unit sizing, executes at the next modeled open, and pays proxy charges at that date. It targets zero stock exposure on 911 sessions and has only 3.016% mean target exposure.

| Metric | LowVol stock account | Exposure-matched ETF base | Exposure-matched ETF stress |
|---|---:|---:|---:|
| Cumulative net return | 8.69% | 4.06% | 2.37% |
| Sharpe | 0.90 | 0.85 | 0.51 |
| Max drawdown | 3.51% | 1.35% | 1.59% |
| Modelled fees | INR 549.98 | INR 1,767.55 | INR 3,406.90 |

The daily ETF rebalance trades much more often than the stock account, and is not an equivalent trade-frequency control. Its cost and timing sensitivity cannot qualify a holdout. The stock account's overall return also remains below the 17.5%-allocation monthly equity ETF diagnostic. Its drawdown exceeds the exposure-matched controls. The exposure attribution is useful evidence that inactivity matters, not proof of an approved stock-selection edge. See `exposure_benchmark_lowvol_2026-12-20.json`.

The independently reconstructed accounts reconciled all 223 base and 213 stress fills and their terminal balances. A zero-fee, zero-slippage diagnostic returned 5.94% with Sharpe 1.21 and drawdown 1.16%, reinforcing that the comparison is not evidence of risk-adjusted superiority. See `exposure_benchmark_lowvol_audit_2026-12-20.json`.

Before the suspension (July 2020–29 October 2021), the stock account had already accrued 8.76% return, versus 4.24% costed or 6.00% frictionless lagged-exposure ETF return. The stock Sharpe was 1.82 versus 2.47 frictionless ETF Sharpe, with 3.38% versus 1.16% drawdown. The four losing months July–October 2021 were small account losses, but triggered the pre-existing four-month risk control. This explains the prolonged inactivity without establishing that the suspension should be removed. See `exposure_benchmark_lowvol_pre_suspension_2026-12-20.json`.

## Corrected Plain and High52 attributions

The other two account replays also completed on all 1,328 cash dates. All base, stressed and zero-fee/zero-slippage ETF fill ledgers independently reconciled.

| Candidate | Stock return | ETF base | ETF stress | ETF frictionless | Mean lagged allocation | Suspended sessions | Stock/max frictionless ETF drawdown | Stock/frictionless ETF Sharpe |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Plain | 12.00% | 4.91% | 2.52% | 7.03% | 3.80% | 974 | 3.12% / 1.13% | 1.06 / 1.22 |
| High52 | 4.46% | 0.35% | -2.47% | 3.12% | 4.53% | 662 | 3.98% / 1.58% | 0.52 / 0.53 |
| LowVol | 8.69% | 4.06% | 2.37% | 5.94% | 3.02% | 994 | 3.51% / 1.16% | 0.90 / 1.21 |

All three beat their lagged-exposure ETF return, but none beats its zero-cost ETF Sharpe or drawdown, and none beats the 17.5% monthly-rebalanced passive ETF return. The data are repeatedly inspected development history; the attribution cannot justify real-money release. See `exposure_benchmark_plain_high52_2026-12-20.json` and `exposure_benchmark_plain_high52_frictionless_2026-12-20.json`.

## Affordability-aware momentum revision

The new fixed candidate uses the completed raw close to screen out stocks whose single unit is above the diagnostic INR 1,750 position budget, before applying the unchanged LowVol ranking. The threshold follows from the existing account capital and diagnostic allocation rather than optimizing historical prices. See `PREREG_MOMENTUM_AFFORDABLE_2026-12-20.md`.

| Metric | Original LowVol | Affordable LowVol revision | Fixed monthly ETF benchmark |
|---|---:|---:|---:|
| Net cumulative return | 8.69% | 14.95% | 18.94% |
| Sharpe | 0.90 | 1.21 | 1.45 |
| Max drawdown | 3.51% | 3.11% | 2.99% |
| Fills | 58 | 132 | 56 |

The revised account completes all 1,328 sessions without stale marks or unresolved actions. Its combined affordability/cash/liquidity skip reason falls from 1,217 to zero, but no-position-slot skips emerge (52), UNKNOWN-sector rejections increase (1 to 19), and transaction costs rise from INR 549.98 to INR 1,239.31. It delays the four-losing-month suspension from 1 November to 1 December 2021; it does not remove the suspension. Despite improving all three metrics versus the original stock account, it fails all three required comparisons versus the fixed monthly ETF control. The report is `momentum_affordable_2026-12-20.json`. No further parameter optimization on this already inspected period, no registration, no holdout access, no promotion.

```powershell
python -m india_quant.research.momentum_trend_filter --root ../qdata --reports research/reports --corrected-baseline research/reports/exposure_benchmark_lowvol_2026-12-20.json --rule affordable --output research/reports/momentum_affordable_reproduction.json
```

Reproduction (use a new report filename; the CLIs refuse to overwrite):

```powershell
python -m india_quant.research.exposure_benchmark --root ../qdata --reports research/reports --strategy mom2_lowvol --output research/reports/exposure_benchmark_reproduction.json
python -m india_quant.research.momentum_trend_filter --root ../qdata --reports research/reports --corrected-baseline research/reports/exposure_benchmark_lowvol_2026-12-20.json --output research/reports/momentum_trend_filter_reproduction.json
```

## Prospective execution qualification

The target observer now refuses last-price-only or synthetic depth quotes. It requires actual bid/ask and both quantities, rejects non-finite prices, volumes and quantities, and records accepted orders needing execution-window coverage. Qualification needs actual usable quotes after activation and before the two-minute cutoff for all accepted orders, in addition to the earlier opening and accounting requirements. Missing coverage and modeled-spread fills are excluded. This remains a simulated execution path, not exchange fills.

The three available normalized recorder journals were inspected: 16 and 17 November had no eligible opening quote events; 20 November had 1,339 eligible opening cash quote events with actual two-sided depth for ten symbols. These existing records do not count as prospective target observations.

## Verification and release

48 focused tests passed after the calendar, execution, audit, checkpoint, affordability-rule and withdrawn-candidate recorder changes. An additional 50 tests across the five disjoint portfolio, monthly-cycle, target-replay-limit and benchmark suites passed. The cash-row reader's Arrow filters matched the old output exactly on the 2 March 2024 archive (2,129 rows). These are targeted suites, not a fresh full-suite pass. The raw and adjusted data remain through 17 December, and no December 18 archive is present in the local raw store. All three readiness checks returned not ready on 20 December; the coordinator took no action on Sunday. No historical download, live order, release override or holdout access occurred. Future work includes forward observations and external broker/calendar/data verification.
