# mom2_high52@1: development stage

Experiment E00339, 2026-11-19. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 708 | yes |
| average net R | > 0.0 | 0.2325 | yes |
| profit factor (net) | >= 1.1 | 1.723 | yes |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 708,
 "win_rate": 0.5127,
 "avg_r": 0.2718,
 "avg_r_net": 0.2325,
 "sum_r_net": 164.64,
 "profit_factor": 1.723,
 "max_drawdown_r": 38.69,
 "net_inr": 160086.25,
 "costs_inr": 25811.91,
 "avg_hold_days": 38.4,
 "data_ended": 16,
 "by_year": {
  "2020": {
   "trades": 72,
   "avg_r_net": 0.8817
  },
  "2021": {
   "trades": 152,
   "avg_r_net": 0.3568
  },
  "2022": {
   "trades": 120,
   "avg_r_net": -0.0165
  },
  "2023": {
   "trades": 133,
   "avg_r_net": 0.2837
  },
  "2024": {
   "trades": 146,
   "avg_r_net": 0.0421
  },
  "2025": {
   "trades": 85,
   "avg_r_net": 0.0592
  }
 },
 "performance": {
  "trades": 708,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 1.157,
  "sortino": 2.418,
  "recovery_factor": 4.256,
  "worst_trade_r": -3.5872,
  "tail_loss_5pct_r": -1.8695,
  "worst_month_r": -13.927,
  "round_trips_per_year": 132.7,
  "turnover_inr_per_year": 2513622.0,
  "cost_to_gross_profit": 0.0671,
  "cost_to_total_gross": 0.1388,
  "exposure": 0.9995,
  "avg_open_positions": 14.3,
  "max_consecutive_losses": 16,
  "positive_months": 0.6094,
  "monthly": {
   "2020-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2020-08": {
    "trades": 11,
    "sum_r_net": 16.094,
    "net_inr": 15527.56
   },
   "2020-09": {
    "trades": 11,
    "sum_r_net": -3.158,
    "net_inr": -3139.64
   },
   "2020-10": {
    "trades": 12,
    "sum_r_net": 13.616,
    "net_inr": 13029.9
   },
   "2020-11": {
    "trades": 10,
    "sum_r_net": -3.439,
    "net_inr": -3535.42
   },
   "2020-12": {
    "trades": 13,
    "sum_r_net": 28.991,
    "net_inr": 28225.84
   },
   "2021-01": {
    "trades": 14,
    "sum_r_net": 9.323,
    "net_inr": 9130.75
   },
   "2021-02": {
    "trades": 14,
    "sum_r_net": -1.387,
    "net_inr": -1280.83
   },
   "2021-03": {
    "trades": 13,
    "sum_r_net": 13.876,
    "net_inr": 13606.11
   },
   "2021-04": {
    "trades": 10,
    "sum_r_net": -1.317,
    "net_inr": -1339.22
   },
   "2021-05": {
    "trades": 13,
    "sum_r_net": 13.279,
    "net_inr": 13195.82
   },
   "2021-06": {
    "trades": 10,
    "sum_r_net": 5.941,
    "net_inr": 5836.2
   },
   "2021-07": {
    "trades": 11,
    "sum_r_net": 14.291,
    "net_inr": 13760.13
   },
   "2021-08": {
    "trades": 13,
    "sum_r_net": 9.834,
    "net_inr": 9095.0
   },
   "2021-09": {
    "trades": 14,
    "sum_r_net": 4.532,
    "net_inr": 3165.83
   },
   "2021-10": {
    "trades": 13,
    "sum_r_net": -0.458,
    "net_inr": 251.86
   },
   "2021-11": {
    "trades": 12,
    "sum_r_net": 6.056,
    "net_inr": 5622.25
   },
   "2021-12": {
    "trades": 15,
    "sum_r_net": -9.073,
    "net_inr": -8201.39
   },
   "2022-01": {
    "trades": 11,
    "sum_r_net": 2.239,
    "net_inr": 2427.9
   },
   "2022-02": {
    "trades": 11,
    "sum_r_net": -10.161,
    "net_inr": -8931.21
   },
   "2022-03": {
    "trades": 10,
    "sum_r_net": -9.943,
    "net_inr": -9606.79
   },
   "2022-04": {
    "trades": 12,
    "sum_r_net": -1.291,
    "net_inr": -1279.29
   },
   "2022-05": {
    "trades": 11,
    "sum_r_net": 0.773,
    "net_inr": 779.08
   },
   "2022-06": {
    "trades": 7,
    "sum_r_net": -3.13,
    "net_inr": -3171.62
   },
   "2022-07": {
    "trades": 9,
    "sum_r_net": -8.098,
    "net_inr": -7887.51
   },
   "2022-08": {
    "trades": 10,
    "sum_r_net": 9.543,
    "net_inr": 9158.9
   },
   "2022-09": {
    "trades": 8,
    "sum_r_net": 9.372,
    "net_inr": 9104.04
   },
   "2022-10": {
    "trades": 11,
    "sum_r_net": 2.469,
    "net_inr": 2490.9
   },
   "2022-11": {
    "trades": 8,
    "sum_r_net": 2.048,
    "net_inr": 2055.37
   },
   "2022-12": {
    "trades": 13,
    "sum_r_net": 6.312,
    "net_inr": 5910.0
   },
   "2023-01": {
    "trades": 10,
    "sum_r_net": -1.539,
    "net_inr": -1408.66
   },
   "2023-02": {
    "trades": 11,
    "sum_r_net": -4.964,
    "net_inr": -4869.18
   },
   "2023-03": {
    "trades": 9,
    "sum_r_net": -2.973,
    "net_inr": -2805.81
   },
   "2023-04": {
    "trades": 10,
    "sum_r_net": 0.527,
    "net_inr": 523.96
   },
   "2023-05": {
    "trades": 7,
    "sum_r_net": 1.651,
    "net_inr": 1563.78
   },
   "2023-06": {
    "trades": 11,
    "sum_r_net": 9.004,
    "net_inr": 8893.6
   },
   "2023-07": {
    "trades": 11,
    "sum_r_net": 9.934,
    "net_inr": 9513.25
   },
   "2023-08": {
    "trades": 14,
    "sum_r_net": 1.603,
    "net_inr": 1367.09
   },
   "2023-09": {
    "trades": 9,
    "sum_r_net": 4.08,
    "net_inr": 3989.94
   },
   "2023-10": {
    "trades": 12,
    "sum_r_net": 5.678,
    "net_inr": 5414.61
   },
   "2023-11": {
    "trades": 14,
    "sum_r_net": -9.666,
    "net_inr": -8996.2
   },
   "2023-12": {
    "trades": 14,
    "sum_r_net": 17.564,
    "net_inr": 16392.61
   },
   "2024-01": {
    "trades": 12,
    "sum_r_net": 2.834,
    "net_inr": 2394.69
   },
   "2024-02": {
    "trades": 14,
    "sum_r_net": 2.811,
    "net_inr": 2493.32
   },
   "2024-03": {
    "trades": 15,
    "sum_r_net": 3.102,
    "net_inr": 2948.71
   },
   "2024-04": {
    "trades": 10,
    "sum_r_net": -1.615,
    "net_inr": -1648.77
   },
   "2024-05": {
    "trades": 15,
    "sum_r_net": 1.143,
    "net_inr": 1085.72
   },
   "2024-06": {
    "trades": 10,
    "sum_r_net": 2.714,
    "net_inr": 1840.71
   },
   "2024-07": {
    "trades": 10,
    "sum_r_net": 1.814,
    "net_inr": 1761.37
   },
   "2024-08": {
    "trades": 15,
    "sum_r_net": 6.776,
    "net_inr": 6453.42
   },
   "2024-09": {
    "trades": 12,
    "sum_r_net": 5.751,
    "net_inr": 5282.81
   },
   "2024-10": {
    "trades": 11,
    "sum_r_net": -0.177,
    "net_inr": -334.51
   },
   "2024-11": {
    "trades": 13,
    "sum_r_net": -8.455,
    "net_inr": -7572.35
   },
   "2024-12": {
    "trades": 10,
    "sum_r_net": -4.502,
    "net_inr": -3913.73
   },
   "2025-01": {
    "trades": 8,
    "sum_r_net": 4.545,
    "net_inr": 4112.02
   },
   "2025-02": {
    "trades": 11,
    "sum_r_net": -13.927,
    "net_inr": -11465.9
   },
   "2025-03": {
    "trades": 7,
    "sum_r_net": -8.0,
    "net_inr": -7625.31
   },
   "2025-04": {
    "trades": 3,
    "sum_r_net": -0.235,
    "net_inr": -359.16
   },
   "2025-05": {
    "trades": 8,
    "sum_r_net": 0.78,
    "net_inr": 702.18
   },
   "2025-06": {
    "trades": 9,
    "sum_r_net": 1.555,
    "net_inr": 1298.19
   },
   "2025-07": {
    "trades": 7,
    "sum_r_net": 6.726,
    "net_inr": 6510.09
   },
   "2025-08": {
    "trades": 11,
    "sum_r_net": -0.553,
    "net_inr": -609.84
   },
   "2025-09": {
    "trades": 11,
    "sum_r_net": -0.365,
    "net_inr": 67.07
   },
   "2025-10": {
    "trades": 24,
    "sum_r_net": 13.881,
    "net_inr": 13086.01
   }
  }
 },
 "skipped_entries": {
  "total": 27,
  "by_reason": {
   "below 1 share by risk or capital": 27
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
  "checked": 708,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 708,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "mom2_high52@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 10,
  "values_compared": 2885941,
  "engine_trades_compared": 7470
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
