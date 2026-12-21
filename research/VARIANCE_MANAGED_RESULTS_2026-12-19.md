# Variance-managed NIFTYBEES

The fixed exploratory rule reduces exposure when trailing realised variance
rises. The rule and assumptions are in
[the preregistration](PREREG_VARIANCE_MANAGED_2026-12-19.md).
The motivation is Moreira and Muir's
[Volatility Managed Portfolios](https://www.nber.org/system/files/working_papers/w22208/w22208.pdf).
Their results do not validate this Indian ETF implementation.

## Development results

The simulation covers July 2020 through October 2025. It uses whole units,
dated delivery charges, 5 bps adverse slippage per side, no dividends or cash
interest, and monthly decisions based on completed closes.

| Account | Return | Max drawdown | Volatility | Sharpe | Fees |
| --- | ---: | ---: | ---: | ---: | ---: |
| Variance-managed | 18.51% | 2.80% | 2.11% | 1.54 | ₹671.37 |
| Passive, 17.5% initial weight | 28.62% | 5.49% | 3.61% | 1.34 | ₹21.03 |
| Passive, ex-post volatility match | 15.66% | 3.34% | 2.11% | 1.32 | ₹11.51 |

The matched weight was chosen using the same sample's realised volatility.
This is a diagnostic comparison and cannot establish out-of-sample alpha.
The managed account traded ₹134,100.67 of notional. Its lower drawdown comes
with lower exposure and lower absolute return than the full passive account.

## Reproduce

```powershell
python -m india_quant.research.variance_managed --root ../qdata --output research/reports/variance_managed_reproduction.json --volatility-sensitivity
python -m pytest -q tests/test_variance_managed.py
```

The [detailed results](reports/variance_managed_sensitivity_2026-12-19.json)
include decisions and fills. No holdout was opened and no live or paper
strategy status was promoted. A pre-specified independent evaluation and
prospective execution evidence remain necessary.

## Execution audit

A separate accounting pass checked opening fill prices, dated fees, cash,
inventory, closing value and prior-close signal weights. All 57 baseline
managed fills reconciled. The fee check uses the project's existing cost
schedule, so it does not independently verify broker tariffs.

| Slippage per side | Managed return | Managed drawdown | Passive return |
| --- | ---: | ---: | ---: |
| 5 bps | 18.51% | 2.80% | 28.62% |
| 10 bps | 18.43% | 2.80% | 28.61% |
| 20 bps | 18.28% | 2.81% | 28.59% |

See [audit results](reports/variance_audit_2026-12-19.json). These stresses
use the same development data and do not qualify an independent holdout.

## Chronological robustness check (19 December)

The same fixed rule was evaluated in five calendar-year folds. Each account
starts with INR 100,000 in each fold. Passive comparison weights were
calibrated only from the preceding year's development observations. All
folds use the same costs and are reconciled by the stricter audit.

| Fold | Managed return | Full passive | Prior-calibrated passive | Managed drawdown | Prior-calibrated drawdown |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2021 | 3.20% | 3.26% | 2.81% | 1.72% | 1.84% |
| 2022 | 0.93% | 0.72% | 0.65% | 2.14% | 2.60% |
| 2023 | 3.11% | 3.37% | 2.68% | 1.40% | 1.10% |
| 2024 | 1.52% | 1.68% | 1.62% | 1.89% | 2.07% |
| 2025 through October | 1.43% | 1.73% | 1.57% | 1.50% | 1.34% |

The rule beats the prior-calibrated passive return in three of five folds,
but underperforms in the two most recent folds and has a lower Sharpe in
three of five. The results do not support promotion. The full development
period is already inspected, so these folds are chronological diagnostics,
not independent confirmatory evidence.

The stricter accounting audit replays every daily mark and monthly decision,
checks every fill's size, date, direction, price and charges, and rejects
missing and extra events or corrupted risk metrics. All 1,369 ETF dates
match the cash dataset within the loaded development/warmup interval. This
cross-check cannot establish that the cash dataset itself has no missing
market-wide sessions. No holdout access or status change was made.

Reproduce the [chronological results](reports/variance_chronological_2026-12-19.json)
and [enhanced audit](reports/variance_audit_full_2026-12-19.json) with:

```powershell
python -m india_quant.research.variance_chronological --root ../qdata --output research/reports/variance_chronological_reproduction.json
python -m india_quant.research.variance_audit --root ../qdata --output research/reports/variance_audit_full_reproduction.json
```
