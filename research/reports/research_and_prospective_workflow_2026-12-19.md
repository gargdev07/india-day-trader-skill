# Research and prospective workflow continuation, 19 December 2026

## New development-only candidates

The equity/gold inverse-volatility allocation and afternoon market direction proxy were specified before testing. Neither accessed the locked holdout or changed the registry. The first is motivated by Maillard et al., DOI 10.3905/jpm.2010.36.4.060; the second by Gao et al., DOI 10.1016/j.jfineco.2018.05.009. Both are distinct local experiments and cannot inherit their papers' performance claims.

### Risk-balanced ETF sleeve (July 2020 to October 2025)

| Rule | Base net return | Base Sharpe | Base drawdown | Stressed net return |
| --- | ---: | ---: | ---: | ---: |
| Risk balance | 16.99% | 1.88 | 1.50% | 15.52% |
| Equal weight | 17.06% | 1.86 | 1.43% | 15.89% |
| Equity-only monthly | 18.94% | 1.45 | 2.99% | 18.23% |
| Gold-only monthly | 16.03% | 1.20 | 4.34% | 15.24% |

Matched monthly rebalancing and 17.5% prior-close target exposure across every comparator. Whole units, dates and fill sizes reconciled. ETF costs are represented by a delivery-equity proxy; no income taxes, interest or distributions. Risk balance beat equal-weight return in only two of five calendar folds in each cost scenario. Exploratory screen failed. No promotion.

### Afternoon direction proxy (November 2021 to October 2025)

The first run had a hindsight selection substitution problem; the revised implementation selects by morning traded value before inspecting full-day stock quality. A further correction reconstructs actual traded units for validated split-adjusted days. Both earlier reports are retained and superseded. The corrected as-traded version has 981 underlying market sessions, 951 candidate sessions, 446 executed conditional trades, 88 unresolved conditional sessions and 159 unresolved unconditional sessions.

| Rule | Base net INR | Stress net INR |
| --- | ---: | ---: |
| Conditional long | -4,370.31 | -10,048.38 |
| Unconditional long | -7,398.76 | -17,444.48 |

Gross conditional P&L was also negative. All four 2022-2025 annual conditional results were negative in both scenarios. The screen failed on positive net, positive years and unresolved observations. Retire this rule from further tuning on the same data. No promotion.

## Operational work

The monthly paper coordinator automatically plans and executes eligible prospective captures/observations from the existing daily CLI. It checks today's primary calendar, completed cash watermark, stopped recorder, corresponding normalized file list, follower telemetry and news journal. It cannot rehabilitate historical sessions into prospective experience. The supervisor adds prior verified targets and held stocks to its recorder subscriptions. The existing strategy definitions, risk gates and live lock are unchanged.

The read-only check on 19 December returns waiting (no verified session today). Scheduler access returned `Access to a CIM resource was not available to the client`; unattended persistence remains unverified. NSE archive DNS still did not resolve locally and validated cash data remain through 17 December. No bulk data download, broker login, orders or real-money activity occurred.

Reports: `etf_risk_balance_2026-12-19.json`, `afternoon_direction_as_traded_2026-12-19.json`. The underlying code and protocol files provide reproducible commands. Both strategies use already-inspected development data and are not independently validated candidates.

## Verification

- Final focused regression: 58 passed (research candidates, daily reliability, readiness, paper approval and prospective coordinator).
- Coordinator-specific expanded run: 6 passed, including simulated current-month capture and recorder subscription extension.
- Operations and session-recovery regression: 50 passed. These runs overlap in test coverage; do not add them to the earlier full-suite count as unique tests.
- Actual coordinator execution on the current Saturday wrote only its waiting status, with zero target actions. No new prospective session was recorded.
- Current official-calendar search returned no 2027 capital-market holiday circular; the 2027 calendar was left unmodified.
