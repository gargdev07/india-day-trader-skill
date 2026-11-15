# fut_vol_breakout@1: revision_development stage

Experiment E00288, 2026-11-16. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 259 | yes |
| average net R | > 0.0 | 0.0815 | yes |
| profit factor (net) | >= 1.1 | 1.207 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 259,
 "win_rate": 0.5058,
 "avg_r": 0.0993,
 "avg_r_net": 0.0815,
 "sum_r_net": 21.12,
 "profit_factor": 1.207,
 "max_drawdown_r": 19.32,
 "net_inr": 409102.25,
 "costs_inr": 61189.22,
 "avg_hold_days": 4.9,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 24,
   "avg_r_net": 0.1059
  },
  "2021": {
   "trades": 41,
   "avg_r_net": -0.0957
  },
  "2022": {
   "trades": 54,
   "avg_r_net": 0.2008
  },
  "2023": {
   "trades": 46,
   "avg_r_net": 0.1745
  },
  "2024": {
   "trades": 51,
   "avg_r_net": -0.1549
  },
  "2025": {
   "trades": 43,
   "avg_r_net": 0.2683
  }
 },
 "performance": {
  "trades": 259,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.479,
  "sortino": 0.815,
  "recovery_factor": 1.093,
  "worst_trade_r": -2.6747,
  "tail_loss_5pct_r": -1.3043,
  "worst_month_r": -5.535,
  "round_trips_per_year": 48.5,
  "turnover_inr_per_year": 81263955.0,
  "cost_to_gross_profit": 0.0338,
  "cost_to_total_gross": 0.1301,
  "exposure": 0.5295,
  "avg_open_positions": 0.782,
  "max_consecutive_losses": 8,
  "positive_months": 0.5,
  "monthly": {
   "2020-07": {
    "trades": 3,
    "sum_r_net": -1.309,
    "net_inr": -26093.94
   },
   "2020-08": {
    "trades": 4,
    "sum_r_net": 0.143,
    "net_inr": 9328.94
   },
   "2020-09": {
    "trades": 4,
    "sum_r_net": 0.971,
    "net_inr": 13548.77
   },
   "2020-10": {
    "trades": 5,
    "sum_r_net": 1.15,
    "net_inr": 23114.97
   },
   "2020-11": {
    "trades": 5,
    "sum_r_net": 4.662,
    "net_inr": 73338.13
   },
   "2020-12": {
    "trades": 3,
    "sum_r_net": -3.076,
    "net_inr": -34935.29
   },
   "2021-01": {
    "trades": 2,
    "sum_r_net": -2.186,
    "net_inr": -21605.9
   },
   "2021-02": {
    "trades": 8,
    "sum_r_net": -1.347,
    "net_inr": -18847.03
   },
   "2021-03": {
    "trades": 3,
    "sum_r_net": -0.638,
    "net_inr": -7627.01
   },
   "2021-04": {
    "trades": 4,
    "sum_r_net": 1.263,
    "net_inr": 31068.15
   },
   "2021-05": {
    "trades": 2,
    "sum_r_net": 1.182,
    "net_inr": 18864.51
   },
   "2021-06": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2021-07": {
    "trades": 2,
    "sum_r_net": -0.009,
    "net_inr": 254.28
   },
   "2021-08": {
    "trades": 3,
    "sum_r_net": -0.437,
    "net_inr": -5747.46
   },
   "2021-09": {
    "trades": 6,
    "sum_r_net": -0.609,
    "net_inr": -10898.03
   },
   "2021-10": {
    "trades": 3,
    "sum_r_net": -1.371,
    "net_inr": -14090.19
   },
   "2021-11": {
    "trades": 5,
    "sum_r_net": 0.319,
    "net_inr": 7069.01
   },
   "2021-12": {
    "trades": 3,
    "sum_r_net": -0.091,
    "net_inr": 259.78
   },
   "2022-01": {
    "trades": 3,
    "sum_r_net": 5.219,
    "net_inr": 55377.0
   },
   "2022-02": {
    "trades": 5,
    "sum_r_net": -2.02,
    "net_inr": -36446.48
   },
   "2022-03": {
    "trades": 4,
    "sum_r_net": -1.289,
    "net_inr": -35459.31
   },
   "2022-04": {
    "trades": 4,
    "sum_r_net": -1.45,
    "net_inr": -24122.2
   },
   "2022-05": {
    "trades": 6,
    "sum_r_net": 1.76,
    "net_inr": 24111.03
   },
   "2022-06": {
    "trades": 4,
    "sum_r_net": 3.432,
    "net_inr": 41851.26
   },
   "2022-07": {
    "trades": 3,
    "sum_r_net": 2.594,
    "net_inr": 26355.46
   },
   "2022-08": {
    "trades": 7,
    "sum_r_net": -1.092,
    "net_inr": -13199.75
   },
   "2022-09": {
    "trades": 6,
    "sum_r_net": 1.385,
    "net_inr": 19217.78
   },
   "2022-10": {
    "trades": 2,
    "sum_r_net": 0.833,
    "net_inr": 12547.77
   },
   "2022-11": {
    "trades": 3,
    "sum_r_net": 0.159,
    "net_inr": 1739.4
   },
   "2022-12": {
    "trades": 6,
    "sum_r_net": 0.851,
    "net_inr": 1622.36
   },
   "2023-01": {
    "trades": 2,
    "sum_r_net": -0.565,
    "net_inr": -4836.45
   },
   "2023-02": {
    "trades": 2,
    "sum_r_net": 1.838,
    "net_inr": 18419.38
   },
   "2023-03": {
    "trades": 6,
    "sum_r_net": -0.655,
    "net_inr": -6553.78
   },
   "2023-04": {
    "trades": 2,
    "sum_r_net": 1.858,
    "net_inr": 17221.08
   },
   "2023-05": {
    "trades": 4,
    "sum_r_net": 1.471,
    "net_inr": 10165.85
   },
   "2023-06": {
    "trades": 5,
    "sum_r_net": -4.546,
    "net_inr": -25536.26
   },
   "2023-07": {
    "trades": 4,
    "sum_r_net": 4.595,
    "net_inr": 26646.18
   },
   "2023-08": {
    "trades": 3,
    "sum_r_net": -1.808,
    "net_inr": -12702.17
   },
   "2023-09": {
    "trades": 4,
    "sum_r_net": 1.182,
    "net_inr": 9591.04
   },
   "2023-10": {
    "trades": 6,
    "sum_r_net": 1.778,
    "net_inr": 10621.72
   },
   "2023-11": {
    "trades": 3,
    "sum_r_net": 0.779,
    "net_inr": 5428.54
   },
   "2023-12": {
    "trades": 5,
    "sum_r_net": 3.596,
    "net_inr": 16729.36
   },
   "2024-01": {
    "trades": 6,
    "sum_r_net": -2.462,
    "net_inr": -15569.45
   },
   "2024-02": {
    "trades": 2,
    "sum_r_net": -0.716,
    "net_inr": -10631.12
   },
   "2024-03": {
    "trades": 4,
    "sum_r_net": -0.174,
    "net_inr": -760.31
   },
   "2024-04": {
    "trades": 3,
    "sum_r_net": 0.515,
    "net_inr": 3538.12
   },
   "2024-05": {
    "trades": 5,
    "sum_r_net": -3.144,
    "net_inr": -26243.88
   },
   "2024-06": {
    "trades": 7,
    "sum_r_net": -5.535,
    "net_inr": -52458.11
   },
   "2024-07": {
    "trades": 2,
    "sum_r_net": -2.068,
    "net_inr": -17618.17
   },
   "2024-08": {
    "trades": 4,
    "sum_r_net": -0.267,
    "net_inr": -3266.83
   },
   "2024-09": {
    "trades": 6,
    "sum_r_net": 2.111,
    "net_inr": 25541.75
   },
   "2024-10": {
    "trades": 4,
    "sum_r_net": 3.104,
    "net_inr": 15409.56
   },
   "2024-11": {
    "trades": 6,
    "sum_r_net": -3.083,
    "net_inr": -43786.6
   },
   "2024-12": {
    "trades": 3,
    "sum_r_net": 2.782,
    "net_inr": 33993.53
   },
   "2025-01": {
    "trades": 6,
    "sum_r_net": 0.762,
    "net_inr": 10506.79
   },
   "2025-02": {
    "trades": 3,
    "sum_r_net": -1.371,
    "net_inr": -44581.62
   },
   "2025-03": {
    "trades": 3,
    "sum_r_net": 3.581,
    "net_inr": 86481.17
   },
   "2025-04": {
    "trades": 5,
    "sum_r_net": 6.998,
    "net_inr": 250727.8
   },
   "2025-05": {
    "trades": 2,
    "sum_r_net": -0.131,
    "net_inr": -5134.85
   },
   "2025-06": {
    "trades": 5,
    "sum_r_net": -1.63,
    "net_inr": -33179.49
   },
   "2025-07": {
    "trades": 6,
    "sum_r_net": -2.254,
    "net_inr": -50427.64
   },
   "2025-08": {
    "trades": 5,
    "sum_r_net": -1.012,
    "net_inr": -30432.92
   },
   "2025-09": {
    "trades": 2,
    "sum_r_net": 1.491,
    "net_inr": 35862.15
   },
   "2025-10": {
    "trades": 6,
    "sum_r_net": 5.102,
    "net_inr": 105341.87
   }
  }
 },
 "fill_audit": {
  "clean": true,
  "checked": 259,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 259,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "fut_vol_breakout@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 40,
  "values_compared": 76558,
  "engine_trades_compared": 2592
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
