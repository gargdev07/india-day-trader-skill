# Monthly portfolio risk experiment

The original streak control counted individual stock exits. Each tested monthly portfolio was suspended after four losing exits, producing thousands of rejected entry attempts. The target book now skips new submissions while the broker has paused entries and still permits exits.

The research-only broker counts completed calendar months by marked portfolio equity. Four consecutive negative months suspend the strategy. Daily loss and drawdown checks remain active. The production broker and risk configuration are unchanged.

## Results

The latest replay used public-event guard profile 4, a 2.5% position cap within the 70% sleeve and the development window from 1 July 2020 through 31 October 2025.

| Candidate | Return | Max drawdown | Fills |
| --- | ---: | ---: | ---: |
| Plain | 12.00% | 3.12% | 84 |
| High52 | 4.46% | 3.98% | 350 |
| Lowvol | 8.69% | 3.51% | 58 |
| Matched price-only NIFTYBEES and cash | 28.37% | | |

All three completed without stale marks or assumed bonus listing dates. All three eventually triggered the four-month suspension. The benchmark excludes ETF costs and dividends. Fills use modeled opening liquidity.

These results do not establish an edge. No candidate was promoted, no holdout was opened, and no real orders were submitted. The experiment was designed after reviewing prior development results, so it is exploratory.

## Reproduce

Run `python research/run_public_event_guards.py --root ../qdata --profile 4 --monthly-streak` from the repository root. Results use the suffix `_public_event_guards_v4_monthly_streak_2026-12-17.json`. Earlier experiments are retained in the trial register.
