# mom2_residual@1: revision_development stage

Experiment E00503, 2026-12-13. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 855 | yes |
| average net R | > 0.0 | 0.1764 | yes |
| profit factor (net) | >= 1.1 | 1.636 | yes |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 855,
 "win_rate": 0.5544,
 "avg_r": 0.2154,
 "avg_r_net": 0.1764,
 "sum_r_net": 150.81,
 "profit_factor": 1.636,
 "max_drawdown_r": 43.43,
 "net_inr": 145992.88,
 "costs_inr": 31200.54,
 "avg_hold_days": 32.5,
 "data_ended": 12,
 "by_year": {
  "2020": {
   "trades": 80,
   "avg_r_net": 0.6637
  },
  "2021": {
   "trades": 169,
   "avg_r_net": 0.2934
  },
  "2022": {
   "trades": 163,
   "avg_r_net": 0.0217
  },
  "2023": {
   "trades": 159,
   "avg_r_net": 0.2665
  },
  "2024": {
   "trades": 160,
   "avg_r_net": 0.0168
  },
  "2025": {
   "trades": 124,
   "avg_r_net": -0.0036
  }
 },
 "performance": {
  "trades": 855,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 1.192,
  "sortino": 2.236,
  "recovery_factor": 3.473,
  "worst_trade_r": -5.0945,
  "tail_loss_5pct_r": -2.0231,
  "worst_month_r": -15.261,
  "round_trips_per_year": 160.2,
  "turnover_inr_per_year": 3040064.0,
  "cost_to_gross_profit": 0.0808,
  "cost_to_total_gross": 0.1761,
  "exposure": 0.9995,
  "avg_open_positions": 14.676,
  "max_consecutive_losses": 12,
  "positive_months": 0.625,
  "monthly": {
   "2020-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2020-08": {
    "trades": 12,
    "sum_r_net": 7.356,
    "net_inr": 6844.9
   },
   "2020-09": {
    "trades": 12,
    "sum_r_net": 9.46,
    "net_inr": 9204.17
   },
   "2020-10": {
    "trades": 13,
    "sum_r_net": 5.354,
    "net_inr": 5219.23
   },
   "2020-11": {
    "trades": 15,
    "sum_r_net": -3.164,
    "net_inr": -3037.56
   },
   "2020-12": {
    "trades": 13,
    "sum_r_net": 22.968,
    "net_inr": 22018.75
   },
   "2021-01": {
    "trades": 15,
    "sum_r_net": 11.121,
    "net_inr": 10403.9
   },
   "2021-02": {
    "trades": 11,
    "sum_r_net": 4.117,
    "net_inr": 3889.61
   },
   "2021-03": {
    "trades": 15,
    "sum_r_net": 4.954,
    "net_inr": 4893.94
   },
   "2021-04": {
    "trades": 15,
    "sum_r_net": 3.607,
    "net_inr": 3096.58
   },
   "2021-05": {
    "trades": 15,
    "sum_r_net": 2.273,
    "net_inr": 1635.89
   },
   "2021-06": {
    "trades": 13,
    "sum_r_net": 6.265,
    "net_inr": 5865.39
   },
   "2021-07": {
    "trades": 13,
    "sum_r_net": 7.935,
    "net_inr": 7648.07
   },
   "2021-08": {
    "trades": 14,
    "sum_r_net": 5.952,
    "net_inr": 5870.98
   },
   "2021-09": {
    "trades": 14,
    "sum_r_net": -1.358,
    "net_inr": -1493.89
   },
   "2021-10": {
    "trades": 15,
    "sum_r_net": 0.429,
    "net_inr": 334.54
   },
   "2021-11": {
    "trades": 14,
    "sum_r_net": 3.355,
    "net_inr": 3191.77
   },
   "2021-12": {
    "trades": 15,
    "sum_r_net": 0.005,
    "net_inr": 188.57
   },
   "2022-01": {
    "trades": 15,
    "sum_r_net": 12.053,
    "net_inr": 11935.91
   },
   "2022-02": {
    "trades": 14,
    "sum_r_net": 3.84,
    "net_inr": 4282.72
   },
   "2022-03": {
    "trades": 13,
    "sum_r_net": -4.969,
    "net_inr": -4801.07
   },
   "2022-04": {
    "trades": 14,
    "sum_r_net": 4.739,
    "net_inr": 3797.71
   },
   "2022-05": {
    "trades": 14,
    "sum_r_net": -1.235,
    "net_inr": -739.23
   },
   "2022-06": {
    "trades": 14,
    "sum_r_net": -15.261,
    "net_inr": -14198.28
   },
   "2022-07": {
    "trades": 11,
    "sum_r_net": -2.854,
    "net_inr": -2838.07
   },
   "2022-08": {
    "trades": 15,
    "sum_r_net": 14.397,
    "net_inr": 13922.58
   },
   "2022-09": {
    "trades": 13,
    "sum_r_net": 3.676,
    "net_inr": 3555.06
   },
   "2022-10": {
    "trades": 14,
    "sum_r_net": -4.758,
    "net_inr": -4422.66
   },
   "2022-11": {
    "trades": 12,
    "sum_r_net": 7.078,
    "net_inr": 6921.37
   },
   "2022-12": {
    "trades": 15,
    "sum_r_net": 5.736,
    "net_inr": 5289.52
   },
   "2023-01": {
    "trades": 14,
    "sum_r_net": -6.86,
    "net_inr": -6261.87
   },
   "2023-02": {
    "trades": 12,
    "sum_r_net": -2.696,
    "net_inr": -2904.44
   },
   "2023-03": {
    "trades": 10,
    "sum_r_net": -4.661,
    "net_inr": -4392.78
   },
   "2023-04": {
    "trades": 12,
    "sum_r_net": -9.103,
    "net_inr": -8027.29
   },
   "2023-05": {
    "trades": 15,
    "sum_r_net": 11.483,
    "net_inr": 11255.5
   },
   "2023-06": {
    "trades": 14,
    "sum_r_net": 8.829,
    "net_inr": 8418.73
   },
   "2023-07": {
    "trades": 15,
    "sum_r_net": 9.586,
    "net_inr": 9008.15
   },
   "2023-08": {
    "trades": 14,
    "sum_r_net": 0.828,
    "net_inr": 766.84
   },
   "2023-09": {
    "trades": 12,
    "sum_r_net": 4.468,
    "net_inr": 4144.95
   },
   "2023-10": {
    "trades": 14,
    "sum_r_net": 1.127,
    "net_inr": 1117.75
   },
   "2023-11": {
    "trades": 13,
    "sum_r_net": 5.076,
    "net_inr": 4804.07
   },
   "2023-12": {
    "trades": 13,
    "sum_r_net": 12.05,
    "net_inr": 11615.08
   },
   "2024-01": {
    "trades": 13,
    "sum_r_net": 10.245,
    "net_inr": 9987.99
   },
   "2024-02": {
    "trades": 14,
    "sum_r_net": -1.508,
    "net_inr": -1483.15
   },
   "2024-03": {
    "trades": 14,
    "sum_r_net": -1.481,
    "net_inr": -1366.93
   },
   "2024-04": {
    "trades": 15,
    "sum_r_net": -0.018,
    "net_inr": 17.46
   },
   "2024-05": {
    "trades": 13,
    "sum_r_net": 10.714,
    "net_inr": 10538.19
   },
   "2024-06": {
    "trades": 13,
    "sum_r_net": -1.224,
    "net_inr": -1208.37
   },
   "2024-07": {
    "trades": 13,
    "sum_r_net": 9.073,
    "net_inr": 8777.4
   },
   "2024-08": {
    "trades": 14,
    "sum_r_net": 2.45,
    "net_inr": 2218.11
   },
   "2024-09": {
    "trades": 13,
    "sum_r_net": -1.72,
    "net_inr": -1625.01
   },
   "2024-10": {
    "trades": 13,
    "sum_r_net": -3.071,
    "net_inr": -2778.21
   },
   "2024-11": {
    "trades": 15,
    "sum_r_net": -6.857,
    "net_inr": -6671.85
   },
   "2024-12": {
    "trades": 11,
    "sum_r_net": -2.788,
    "net_inr": -2241.05
   },
   "2025-01": {
    "trades": 14,
    "sum_r_net": -5.749,
    "net_inr": -5057.4
   },
   "2025-02": {
    "trades": 15,
    "sum_r_net": -7.271,
    "net_inr": -6604.5
   },
   "2025-03": {
    "trades": 12,
    "sum_r_net": -14.062,
    "net_inr": -13381.59
   },
   "2025-04": {
    "trades": 14,
    "sum_r_net": 7.484,
    "net_inr": 7799.45
   },
   "2025-05": {
    "trades": 10,
    "sum_r_net": 4.882,
    "net_inr": 4467.42
   },
   "2025-06": {
    "trades": 12,
    "sum_r_net": 2.979,
    "net_inr": 2812.83
   },
   "2025-07": {
    "trades": 11,
    "sum_r_net": 2.799,
    "net_inr": 2485.11
   },
   "2025-08": {
    "trades": 14,
    "sum_r_net": -5.98,
    "net_inr": -5985.12
   },
   "2025-09": {
    "trades": 12,
    "sum_r_net": 3.658,
    "net_inr": 3141.9
   },
   "2025-10": {
    "trades": 24,
    "sum_r_net": 5.061,
    "net_inr": 4125.11
   }
  }
 },
 "skipped_entries": {
  "total": 32,
  "by_reason": {
   "below 1 share by risk or capital": 32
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
  "checked": 855,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 855,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "mom2_residual@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 10,
  "values_compared": 2880487,
  "engine_trades_compared": 8848
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
