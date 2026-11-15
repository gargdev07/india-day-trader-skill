# low_volatility@1: revision_development stage

Experiment E00292, 2026-11-16. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 512 | yes |
| average net R | > 0.0 | 0.0624 | yes |
| profit factor (net) | >= 1.1 | 1.168 | yes |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 512,
 "win_rate": 0.4785,
 "avg_r": 0.1178,
 "avg_r_net": 0.0624,
 "sum_r_net": 31.95,
 "profit_factor": 1.168,
 "max_drawdown_r": 44.62,
 "net_inr": 30618.42,
 "costs_inr": 26826.47,
 "avg_hold_days": 25.7,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 48,
   "avg_r_net": 0.2896
  },
  "2021": {
   "trades": 120,
   "avg_r_net": 0.1503
  },
  "2022": {
   "trades": 67,
   "avg_r_net": -0.355
  },
  "2023": {
   "trades": 110,
   "avg_r_net": 0.2118
  },
  "2024": {
   "trades": 119,
   "avg_r_net": 0.051
  },
  "2025": {
   "trades": 48,
   "avg_r_net": -0.1159
  }
 },
 "performance": {
  "trades": 512,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.377,
  "sortino": 0.69,
  "recovery_factor": 0.716,
  "worst_trade_r": -2.0217,
  "tail_loss_5pct_r": -1.1511,
  "worst_month_r": -11.327,
  "round_trips_per_year": 96.0,
  "turnover_inr_per_year": 3211204.0,
  "cost_to_gross_profit": 0.1198,
  "cost_to_total_gross": 0.467,
  "exposure": 0.8014,
  "avg_open_positions": 7.025,
  "max_consecutive_losses": 17,
  "positive_months": 0.3906,
  "monthly": {
   "2020-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2020-08": {
    "trades": 2,
    "sum_r_net": -2.107,
    "net_inr": -1625.34
   },
   "2020-09": {
    "trades": 12,
    "sum_r_net": -3.415,
    "net_inr": -3681.57
   },
   "2020-10": {
    "trades": 6,
    "sum_r_net": 5.33,
    "net_inr": 5162.0
   },
   "2020-11": {
    "trades": 9,
    "sum_r_net": 3.668,
    "net_inr": 3517.34
   },
   "2020-12": {
    "trades": 10,
    "sum_r_net": 3.22,
    "net_inr": 3067.99
   },
   "2021-01": {
    "trades": 12,
    "sum_r_net": 4.035,
    "net_inr": 3936.38
   },
   "2021-02": {
    "trades": 8,
    "sum_r_net": -2.529,
    "net_inr": -2453.41
   },
   "2021-03": {
    "trades": 9,
    "sum_r_net": 0.046,
    "net_inr": 170.26
   },
   "2021-04": {
    "trades": 12,
    "sum_r_net": 5.598,
    "net_inr": 5358.64
   },
   "2021-05": {
    "trades": 8,
    "sum_r_net": -3.098,
    "net_inr": -2974.23
   },
   "2021-06": {
    "trades": 10,
    "sum_r_net": 7.916,
    "net_inr": 7702.09
   },
   "2021-07": {
    "trades": 12,
    "sum_r_net": 6.267,
    "net_inr": 6078.71
   },
   "2021-08": {
    "trades": 8,
    "sum_r_net": 3.235,
    "net_inr": 3164.55
   },
   "2021-09": {
    "trades": 10,
    "sum_r_net": 16.733,
    "net_inr": 15615.73
   },
   "2021-10": {
    "trades": 19,
    "sum_r_net": -11.327,
    "net_inr": -10854.07
   },
   "2021-11": {
    "trades": 3,
    "sum_r_net": -2.109,
    "net_inr": -1974.09
   },
   "2021-12": {
    "trades": 10,
    "sum_r_net": -4.011,
    "net_inr": -3765.06
   },
   "2022-01": {
    "trades": 17,
    "sum_r_net": -5.153,
    "net_inr": -4746.43
   },
   "2022-02": {
    "trades": 6,
    "sum_r_net": -5.679,
    "net_inr": -5054.5
   },
   "2022-03": {
    "trades": 5,
    "sum_r_net": -1.066,
    "net_inr": -1012.34
   },
   "2022-04": {
    "trades": 4,
    "sum_r_net": -4.224,
    "net_inr": -4048.38
   },
   "2022-05": {
    "trades": 5,
    "sum_r_net": 1.461,
    "net_inr": 1439.7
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
    "trades": 2,
    "sum_r_net": -2.118,
    "net_inr": -1809.65
   },
   "2022-09": {
    "trades": 11,
    "sum_r_net": -3.727,
    "net_inr": -3649.09
   },
   "2022-10": {
    "trades": 5,
    "sum_r_net": 2.851,
    "net_inr": 2739.93
   },
   "2022-11": {
    "trades": 1,
    "sum_r_net": -1.064,
    "net_inr": -1055.75
   },
   "2022-12": {
    "trades": 14,
    "sum_r_net": 2.074,
    "net_inr": 1967.31
   },
   "2023-01": {
    "trades": 7,
    "sum_r_net": -4.877,
    "net_inr": -4717.1
   },
   "2023-02": {
    "trades": 10,
    "sum_r_net": 0.356,
    "net_inr": 317.4
   },
   "2023-03": {
    "trades": 11,
    "sum_r_net": -5.607,
    "net_inr": -5381.17
   },
   "2023-04": {
    "trades": 7,
    "sum_r_net": 3.269,
    "net_inr": 3164.36
   },
   "2023-05": {
    "trades": 3,
    "sum_r_net": -3.261,
    "net_inr": -3153.57
   },
   "2023-06": {
    "trades": 7,
    "sum_r_net": 6.456,
    "net_inr": 6376.15
   },
   "2023-07": {
    "trades": 11,
    "sum_r_net": 8.154,
    "net_inr": 7869.41
   },
   "2023-08": {
    "trades": 12,
    "sum_r_net": 3.798,
    "net_inr": 3376.72
   },
   "2023-09": {
    "trades": 7,
    "sum_r_net": -3.967,
    "net_inr": -3857.24
   },
   "2023-10": {
    "trades": 12,
    "sum_r_net": -1.463,
    "net_inr": -1393.15
   },
   "2023-11": {
    "trades": 8,
    "sum_r_net": 0.16,
    "net_inr": 138.73
   },
   "2023-12": {
    "trades": 12,
    "sum_r_net": 5.504,
    "net_inr": 5428.21
   },
   "2024-01": {
    "trades": 14,
    "sum_r_net": 4.759,
    "net_inr": 4323.64
   },
   "2024-02": {
    "trades": 5,
    "sum_r_net": 4.468,
    "net_inr": 4374.22
   },
   "2024-03": {
    "trades": 11,
    "sum_r_net": -0.115,
    "net_inr": -372.03
   },
   "2024-04": {
    "trades": 12,
    "sum_r_net": -0.667,
    "net_inr": -879.53
   },
   "2024-05": {
    "trades": 8,
    "sum_r_net": -1.071,
    "net_inr": -784.29
   },
   "2024-06": {
    "trades": 11,
    "sum_r_net": -0.389,
    "net_inr": -426.65
   },
   "2024-07": {
    "trades": 7,
    "sum_r_net": 3.536,
    "net_inr": 3408.23
   },
   "2024-08": {
    "trades": 9,
    "sum_r_net": 14.534,
    "net_inr": 13317.42
   },
   "2024-09": {
    "trades": 12,
    "sum_r_net": 2.057,
    "net_inr": 1648.26
   },
   "2024-10": {
    "trades": 16,
    "sum_r_net": -1.064,
    "net_inr": -768.05
   },
   "2024-11": {
    "trades": 6,
    "sum_r_net": -4.384,
    "net_inr": -3914.98
   },
   "2024-12": {
    "trades": 9,
    "sum_r_net": -3.352,
    "net_inr": -3257.37
   },
   "2025-01": {
    "trades": 7,
    "sum_r_net": -0.127,
    "net_inr": -101.98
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
    "trades": 10,
    "sum_r_net": -0.398,
    "net_inr": -399.05
   },
   "2025-07": {
    "trades": 11,
    "sum_r_net": -0.206,
    "net_inr": -170.21
   },
   "2025-08": {
    "trades": 12,
    "sum_r_net": -1.099,
    "net_inr": -1100.37
   },
   "2025-09": {
    "trades": 9,
    "sum_r_net": -1.818,
    "net_inr": -1719.02
   },
   "2025-10": {
    "trades": 5,
    "sum_r_net": -0.995,
    "net_inr": -942.35
   }
  }
 },
 "skipped_entries": {
  "total": 8,
  "by_reason": {
   "below 1 share by risk or capital": 8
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
  "checked": 512,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 512,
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
  "values_compared": 3847918,
  "engine_trades_compared": 5534
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
