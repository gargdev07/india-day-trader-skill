# fut_rsi2@1: revision_development stage

Experiment E00284, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 137 | yes |
| average net R | > 0.0 | -0.0355 | **no** |
| profit factor (net) | >= 1.1 | 0.869 | **no** |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 137,
 "win_rate": 0.5474,
 "avg_r": -0.0248,
 "avg_r_net": -0.0355,
 "sum_r_net": -4.87,
 "profit_factor": 0.869,
 "max_drawdown_r": 13.24,
 "net_inr": -176187.63,
 "costs_inr": 32687.18,
 "avg_hold_days": 5.2,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 14,
   "avg_r_net": 0.0234
  },
  "2021": {
   "trades": 29,
   "avg_r_net": 0.1197
  },
  "2022": {
   "trades": 26,
   "avg_r_net": -0.1638
  },
  "2023": {
   "trades": 24,
   "avg_r_net": -0.1527
  },
  "2024": {
   "trades": 23,
   "avg_r_net": 0.0647
  },
  "2025": {
   "trades": 21,
   "avg_r_net": -0.1061
  }
 },
 "performance": {
  "trades": 137,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.249,
  "sortino": -0.339,
  "recovery_factor": -0.368,
  "worst_trade_r": -1.1311,
  "tail_loss_5pct_r": -1.0723,
  "worst_month_r": -2.516,
  "round_trips_per_year": 25.7,
  "turnover_inr_per_year": 43784554.0,
  "cost_to_gross_profit": 0.0446,
  "cost_to_total_gross": null,
  "exposure": 0.3114,
  "avg_open_positions": 0.439,
  "max_consecutive_losses": 5,
  "positive_months": 0.4375,
  "monthly": {
   "2020-07": {
    "trades": 4,
    "sum_r_net": -0.301,
    "net_inr": -2430.16
   },
   "2020-08": {
    "trades": 3,
    "sum_r_net": -0.644,
    "net_inr": -20323.78
   },
   "2020-09": {
    "trades": 3,
    "sum_r_net": 0.547,
    "net_inr": 20291.44
   },
   "2020-10": {
    "trades": 2,
    "sum_r_net": -0.718,
    "net_inr": -31770.92
   },
   "2020-11": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2020-12": {
    "trades": 2,
    "sum_r_net": 1.444,
    "net_inr": 28804.3
   },
   "2021-01": {
    "trades": 3,
    "sum_r_net": -0.311,
    "net_inr": -13401.71
   },
   "2021-02": {
    "trades": 4,
    "sum_r_net": 3.895,
    "net_inr": 98899.56
   },
   "2021-03": {
    "trades": 2,
    "sum_r_net": -0.553,
    "net_inr": -18544.46
   },
   "2021-04": {
    "trades": 3,
    "sum_r_net": 0.874,
    "net_inr": 28650.26
   },
   "2021-05": {
    "trades": 1,
    "sum_r_net": 0.759,
    "net_inr": 21989.14
   },
   "2021-06": {
    "trades": 2,
    "sum_r_net": 0.53,
    "net_inr": 11216.28
   },
   "2021-07": {
    "trades": 3,
    "sum_r_net": 0.614,
    "net_inr": 8791.85
   },
   "2021-08": {
    "trades": 1,
    "sum_r_net": 0.568,
    "net_inr": 10065.09
   },
   "2021-09": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2021-10": {
    "trades": 2,
    "sum_r_net": 0.495,
    "net_inr": 8914.03
   },
   "2021-11": {
    "trades": 4,
    "sum_r_net": -1.42,
    "net_inr": -31384.74
   },
   "2021-12": {
    "trades": 4,
    "sum_r_net": -1.98,
    "net_inr": -46412.31
   },
   "2022-01": {
    "trades": 3,
    "sum_r_net": -1.848,
    "net_inr": -32983.2
   },
   "2022-02": {
    "trades": 1,
    "sum_r_net": 0.831,
    "net_inr": 14104.61
   },
   "2022-03": {
    "trades": 2,
    "sum_r_net": -0.488,
    "net_inr": -16405.78
   },
   "2022-04": {
    "trades": 1,
    "sum_r_net": -1.01,
    "net_inr": -28745.88
   },
   "2022-05": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-06": {
    "trades": 3,
    "sum_r_net": 0.335,
    "net_inr": 8978.34
   },
   "2022-07": {
    "trades": 5,
    "sum_r_net": -1.186,
    "net_inr": -23482.87
   },
   "2022-08": {
    "trades": 2,
    "sum_r_net": 0.369,
    "net_inr": 8086.16
   },
   "2022-09": {
    "trades": 1,
    "sum_r_net": 0.325,
    "net_inr": 5887.04
   },
   "2022-10": {
    "trades": 2,
    "sum_r_net": -0.886,
    "net_inr": -17302.5
   },
   "2022-11": {
    "trades": 1,
    "sum_r_net": 0.244,
    "net_inr": 2874.71
   },
   "2022-12": {
    "trades": 5,
    "sum_r_net": -0.945,
    "net_inr": -8568.07
   },
   "2023-01": {
    "trades": 3,
    "sum_r_net": -0.732,
    "net_inr": -14593.29
   },
   "2023-02": {
    "trades": 3,
    "sum_r_net": 0.716,
    "net_inr": 12351.01
   },
   "2023-03": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-04": {
    "trades": 2,
    "sum_r_net": -0.87,
    "net_inr": -14914.11
   },
   "2023-05": {
    "trades": 2,
    "sum_r_net": -1.103,
    "net_inr": -9965.23
   },
   "2023-06": {
    "trades": 2,
    "sum_r_net": 1.016,
    "net_inr": 9353.35
   },
   "2023-07": {
    "trades": 1,
    "sum_r_net": -0.17,
    "net_inr": -2073.05
   },
   "2023-08": {
    "trades": 6,
    "sum_r_net": -0.082,
    "net_inr": -2727.11
   },
   "2023-09": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-10": {
    "trades": 4,
    "sum_r_net": -2.516,
    "net_inr": -26874.41
   },
   "2023-11": {
    "trades": 1,
    "sum_r_net": 0.077,
    "net_inr": 1175.34
   },
   "2023-12": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2024-01": {
    "trades": 5,
    "sum_r_net": 1.69,
    "net_inr": 26967.4
   },
   "2024-02": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2024-03": {
    "trades": 2,
    "sum_r_net": -0.249,
    "net_inr": -3974.78
   },
   "2024-04": {
    "trades": 2,
    "sum_r_net": -0.629,
    "net_inr": -8462.93
   },
   "2024-05": {
    "trades": 2,
    "sum_r_net": -0.193,
    "net_inr": -3258.35
   },
   "2024-06": {
    "trades": 1,
    "sum_r_net": 0.586,
    "net_inr": 7003.77
   },
   "2024-07": {
    "trades": 2,
    "sum_r_net": 0.891,
    "net_inr": 10732.73
   },
   "2024-08": {
    "trades": 2,
    "sum_r_net": 0.123,
    "net_inr": 2171.19
   },
   "2024-09": {
    "trades": 2,
    "sum_r_net": 1.785,
    "net_inr": 20486.33
   },
   "2024-10": {
    "trades": 4,
    "sum_r_net": -2.15,
    "net_inr": -37000.14
   },
   "2024-11": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2024-12": {
    "trades": 1,
    "sum_r_net": -0.367,
    "net_inr": -8680.62
   },
   "2025-01": {
    "trades": 1,
    "sum_r_net": 0.507,
    "net_inr": 10535.19
   },
   "2025-02": {
    "trades": 3,
    "sum_r_net": 0.266,
    "net_inr": 12898.2
   },
   "2025-03": {
    "trades": 2,
    "sum_r_net": -2.094,
    "net_inr": -86883.36
   },
   "2025-04": {
    "trades": 5,
    "sum_r_net": -0.757,
    "net_inr": -74455.46
   },
   "2025-05": {
    "trades": 1,
    "sum_r_net": 0.609,
    "net_inr": 40653.39
   },
   "2025-06": {
    "trades": 1,
    "sum_r_net": 0.385,
    "net_inr": 15281.24
   },
   "2025-07": {
    "trades": 3,
    "sum_r_net": 0.909,
    "net_inr": 31995.34
   },
   "2025-08": {
    "trades": 3,
    "sum_r_net": -1.81,
    "net_inr": -69793.42
   },
   "2025-09": {
    "trades": 1,
    "sum_r_net": -1.035,
    "net_inr": -27144.92
   },
   "2025-10": {
    "trades": 1,
    "sum_r_net": 0.793,
    "net_inr": 27212.64
   }
  }
 },
 "fill_audit": {
  "clean": true,
  "checked": 137,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 137,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "fut_rsi2@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 107,
  "values_compared": 165238,
  "engine_trades_compared": 1444
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
