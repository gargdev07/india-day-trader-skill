# low_volatility@1: revision_development stage

Experiment E00242, 2026-11-11. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 518 | yes |
| average net R | > 0.0 | -0.0594 | **no** |
| profit factor (net) | >= 1.1 | 0.865 | **no** |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 518,
 "win_rate": 0.4286,
 "avg_r": 0.0363,
 "avg_r_net": -0.0594,
 "sum_r_net": -30.75,
 "profit_factor": 0.865,
 "max_drawdown_r": 58.28,
 "net_inr": -5153.1,
 "costs_inr": 33578.29,
 "avg_hold_days": 25.1,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 49,
   "avg_r_net": 0.0459
  },
  "2021": {
   "trades": 120,
   "avg_r_net": 0.0426
  },
  "2022": {
   "trades": 67,
   "avg_r_net": -0.4735
  },
  "2023": {
   "trades": 110,
   "avg_r_net": 0.086
  },
  "2024": {
   "trades": 120,
   "avg_r_net": 0.006
  },
  "2025": {
   "trades": 52,
   "avg_r_net": -0.3186
  }
 },
 "performance": {
  "trades": 518,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.375,
  "sortino": -0.557,
  "recovery_factor": -0.528,
  "worst_trade_r": -4.3276,
  "tail_loss_5pct_r": -1.8315,
  "worst_month_r": -9.947,
  "round_trips_per_year": 97.1,
  "turnover_inr_per_year": 4382886.0,
  "cost_to_gross_profit": 0.1666,
  "cost_to_total_gross": 1.1813,
  "exposure": 0.8081,
  "avg_open_positions": 6.941,
  "max_consecutive_losses": 17,
  "positive_months": 0.3438,
  "monthly": {
   "2020-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2020-08": {
    "trades": 3,
    "sum_r_net": -3.503,
    "net_inr": -2396.73
   },
   "2020-09": {
    "trades": 13,
    "sum_r_net": -7.851,
    "net_inr": -7752.95
   },
   "2020-10": {
    "trades": 4,
    "sum_r_net": 4.063,
    "net_inr": 4174.03
   },
   "2020-11": {
    "trades": 10,
    "sum_r_net": 1.451,
    "net_inr": 2135.25
   },
   "2020-12": {
    "trades": 10,
    "sum_r_net": 0.994,
    "net_inr": 937.76
   },
   "2021-01": {
    "trades": 12,
    "sum_r_net": 3.928,
    "net_inr": 3844.34
   },
   "2021-02": {
    "trades": 10,
    "sum_r_net": -5.714,
    "net_inr": -4836.31
   },
   "2021-03": {
    "trades": 8,
    "sum_r_net": -0.669,
    "net_inr": -595.03
   },
   "2021-04": {
    "trades": 11,
    "sum_r_net": 3.822,
    "net_inr": 3684.6
   },
   "2021-05": {
    "trades": 8,
    "sum_r_net": -3.119,
    "net_inr": -2708.03
   },
   "2021-06": {
    "trades": 11,
    "sum_r_net": 4.293,
    "net_inr": 4627.17
   },
   "2021-07": {
    "trades": 11,
    "sum_r_net": 4.909,
    "net_inr": 4906.44
   },
   "2021-08": {
    "trades": 8,
    "sum_r_net": 1.204,
    "net_inr": 1469.0
   },
   "2021-09": {
    "trades": 10,
    "sum_r_net": 16.09,
    "net_inr": 14951.1
   },
   "2021-10": {
    "trades": 18,
    "sum_r_net": -9.947,
    "net_inr": -9538.25
   },
   "2021-11": {
    "trades": 4,
    "sum_r_net": -2.748,
    "net_inr": -2281.29
   },
   "2021-12": {
    "trades": 10,
    "sum_r_net": -4.011,
    "net_inr": -3765.06
   },
   "2022-01": {
    "trades": 16,
    "sum_r_net": -4.412,
    "net_inr": -4015.39
   },
   "2022-02": {
    "trades": 7,
    "sum_r_net": -5.758,
    "net_inr": -5111.74
   },
   "2022-03": {
    "trades": 5,
    "sum_r_net": -0.518,
    "net_inr": -511.18
   },
   "2022-04": {
    "trades": 3,
    "sum_r_net": -3.168,
    "net_inr": -3008.73
   },
   "2022-05": {
    "trades": 6,
    "sum_r_net": 1.157,
    "net_inr": 1140.57
   },
   "2022-06": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-08": {
    "trades": 3,
    "sum_r_net": -3.14,
    "net_inr": -2823.71
   },
   "2022-09": {
    "trades": 10,
    "sum_r_net": -3.946,
    "net_inr": -3671.12
   },
   "2022-10": {
    "trades": 5,
    "sum_r_net": -0.586,
    "net_inr": 146.14
   },
   "2022-11": {
    "trades": 1,
    "sum_r_net": -1.827,
    "net_inr": -447.55
   },
   "2022-12": {
    "trades": 15,
    "sum_r_net": -2.88,
    "net_inr": -1117.57
   },
   "2023-01": {
    "trades": 7,
    "sum_r_net": -6.677,
    "net_inr": -4981.99
   },
   "2023-02": {
    "trades": 9,
    "sum_r_net": -2.112,
    "net_inr": -2117.41
   },
   "2023-03": {
    "trades": 11,
    "sum_r_net": -5.607,
    "net_inr": -5381.17
   },
   "2023-04": {
    "trades": 7,
    "sum_r_net": 1.657,
    "net_inr": 1607.96
   },
   "2023-05": {
    "trades": 3,
    "sum_r_net": -3.362,
    "net_inr": -3272.16
   },
   "2023-06": {
    "trades": 7,
    "sum_r_net": 5.694,
    "net_inr": 5663.73
   },
   "2023-07": {
    "trades": 12,
    "sum_r_net": 7.675,
    "net_inr": 7537.76
   },
   "2023-08": {
    "trades": 12,
    "sum_r_net": 2.648,
    "net_inr": 2244.59
   },
   "2023-09": {
    "trades": 7,
    "sum_r_net": -4.951,
    "net_inr": -4839.76
   },
   "2023-10": {
    "trades": 12,
    "sum_r_net": -1.829,
    "net_inr": -1804.51
   },
   "2023-11": {
    "trades": 8,
    "sum_r_net": -1.241,
    "net_inr": -910.3
   },
   "2023-12": {
    "trades": 11,
    "sum_r_net": 4.548,
    "net_inr": 4513.03
   },
   "2024-01": {
    "trades": 14,
    "sum_r_net": 3.184,
    "net_inr": 2900.79
   },
   "2024-02": {
    "trades": 4,
    "sum_r_net": 2.658,
    "net_inr": 2815.31
   },
   "2024-03": {
    "trades": 12,
    "sum_r_net": -0.542,
    "net_inr": -596.16
   },
   "2024-04": {
    "trades": 12,
    "sum_r_net": -2.403,
    "net_inr": -2018.86
   },
   "2024-05": {
    "trades": 8,
    "sum_r_net": -1.249,
    "net_inr": -572.4
   },
   "2024-06": {
    "trades": 11,
    "sum_r_net": 0.427,
    "net_inr": 350.87
   },
   "2024-07": {
    "trades": 8,
    "sum_r_net": 3.145,
    "net_inr": 3182.67
   },
   "2024-08": {
    "trades": 9,
    "sum_r_net": 13.541,
    "net_inr": 12676.78
   },
   "2024-09": {
    "trades": 12,
    "sum_r_net": 0.757,
    "net_inr": 1668.01
   },
   "2024-10": {
    "trades": 15,
    "sum_r_net": 0.008,
    "net_inr": 276.89
   },
   "2024-11": {
    "trades": 7,
    "sum_r_net": -5.764,
    "net_inr": -3221.16
   },
   "2024-12": {
    "trades": 8,
    "sum_r_net": -2.298,
    "net_inr": -2285.15
   },
   "2025-01": {
    "trades": 8,
    "sum_r_net": -0.204,
    "net_inr": -159.95
   },
   "2025-02": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2025-03": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2025-04": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2025-05": {
    "trades": 1,
    "sum_r_net": -1.048,
    "net_inr": -1002.94
   },
   "2025-06": {
    "trades": 12,
    "sum_r_net": -5.495,
    "net_inr": -1459.39
   },
   "2025-07": {
    "trades": 9,
    "sum_r_net": -0.954,
    "net_inr": -889.8
   },
   "2025-08": {
    "trades": 12,
    "sum_r_net": -3.405,
    "net_inr": -860.33
   },
   "2025-09": {
    "trades": 9,
    "sum_r_net": -1.334,
    "net_inr": -1296.84
   },
   "2025-10": {
    "trades": 9,
    "sum_r_net": -4.328,
    "net_inr": -356.97
   }
  }
 },
 "survivorship_check": {
  "clean": true,
  "reason": "",
  "missing_total": 0,
  "missing_shown": [],
  "master_symbols": 2662,
  "candidates": 2891,
  "ended_symbols": 215
 },
 "fill_audit": {
  "clean": true,
  "checked": 518,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 518,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "low_volatility@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 10,
  "values_compared": 3905106,
  "engine_trades_compared": 5558
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
