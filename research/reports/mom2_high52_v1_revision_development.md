# mom2_high52@1: revision_development stage

Experiment E00379, 2026-12-12. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 708 | yes |
| average net R | > 0.0 | 0.2405 | yes |
| profit factor (net) | >= 1.1 | 1.737 | yes |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 708,
 "win_rate": 0.4972,
 "avg_r": 0.2798,
 "avg_r_net": 0.2405,
 "sum_r_net": 170.27,
 "profit_factor": 1.737,
 "max_drawdown_r": 39.32,
 "net_inr": 166084.63,
 "costs_inr": 25821.83,
 "avg_hold_days": 39.8,
 "data_ended": 16,
 "by_year": {
  "2020": {
   "trades": 72,
   "avg_r_net": 0.9352
  },
  "2021": {
   "trades": 152,
   "avg_r_net": 0.4418
  },
  "2022": {
   "trades": 120,
   "avg_r_net": -0.0261
  },
  "2023": {
   "trades": 133,
   "avg_r_net": 0.2378
  },
  "2024": {
   "trades": 146,
   "avg_r_net": 0.0344
  },
  "2025": {
   "trades": 85,
   "avg_r_net": 0.0266
  }
 },
 "performance": {
  "trades": 708,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 1.137,
  "sortino": 2.363,
  "recovery_factor": 4.331,
  "worst_trade_r": -3.5814,
  "tail_loss_5pct_r": -1.9447,
  "worst_month_r": -14.356,
  "round_trips_per_year": 132.7,
  "turnover_inr_per_year": 2515355.0,
  "cost_to_gross_profit": 0.0656,
  "cost_to_total_gross": 0.1346,
  "exposure": 0.9995,
  "avg_open_positions": 14.819,
  "max_consecutive_losses": 15,
  "positive_months": 0.6094,
  "monthly": {
   "2020-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2020-08": {
    "trades": 11,
    "sum_r_net": 16.368,
    "net_inr": 15801.29
   },
   "2020-09": {
    "trades": 11,
    "sum_r_net": -1.934,
    "net_inr": -1929.42
   },
   "2020-10": {
    "trades": 12,
    "sum_r_net": 13.368,
    "net_inr": 12826.1
   },
   "2020-11": {
    "trades": 10,
    "sum_r_net": -3.976,
    "net_inr": -4055.78
   },
   "2020-12": {
    "trades": 13,
    "sum_r_net": 29.458,
    "net_inr": 28639.55
   },
   "2021-01": {
    "trades": 14,
    "sum_r_net": 11.187,
    "net_inr": 10971.74
   },
   "2021-02": {
    "trades": 14,
    "sum_r_net": 2.646,
    "net_inr": 2387.9
   },
   "2021-03": {
    "trades": 13,
    "sum_r_net": 16.019,
    "net_inr": 15599.2
   },
   "2021-04": {
    "trades": 10,
    "sum_r_net": -0.002,
    "net_inr": -44.99
   },
   "2021-05": {
    "trades": 13,
    "sum_r_net": 17.39,
    "net_inr": 17112.37
   },
   "2021-06": {
    "trades": 10,
    "sum_r_net": 5.111,
    "net_inr": 5057.65
   },
   "2021-07": {
    "trades": 11,
    "sum_r_net": 13.555,
    "net_inr": 13125.31
   },
   "2021-08": {
    "trades": 13,
    "sum_r_net": 10.732,
    "net_inr": 9899.49
   },
   "2021-09": {
    "trades": 14,
    "sum_r_net": 4.641,
    "net_inr": 3320.0
   },
   "2021-10": {
    "trades": 13,
    "sum_r_net": -0.435,
    "net_inr": 309.08
   },
   "2021-11": {
    "trades": 12,
    "sum_r_net": 8.094,
    "net_inr": 7657.75
   },
   "2021-12": {
    "trades": 15,
    "sum_r_net": -8.999,
    "net_inr": -7944.0
   },
   "2022-01": {
    "trades": 11,
    "sum_r_net": 2.473,
    "net_inr": 2677.44
   },
   "2022-02": {
    "trades": 11,
    "sum_r_net": -10.156,
    "net_inr": -8892.25
   },
   "2022-03": {
    "trades": 10,
    "sum_r_net": -8.711,
    "net_inr": -8430.41
   },
   "2022-04": {
    "trades": 12,
    "sum_r_net": -0.567,
    "net_inr": -571.73
   },
   "2022-05": {
    "trades": 11,
    "sum_r_net": 1.55,
    "net_inr": 1518.91
   },
   "2022-06": {
    "trades": 7,
    "sum_r_net": -4.046,
    "net_inr": -4062.13
   },
   "2022-07": {
    "trades": 9,
    "sum_r_net": -10.86,
    "net_inr": -10616.43
   },
   "2022-08": {
    "trades": 10,
    "sum_r_net": 10.969,
    "net_inr": 10589.43
   },
   "2022-09": {
    "trades": 8,
    "sum_r_net": 9.107,
    "net_inr": 8788.78
   },
   "2022-10": {
    "trades": 11,
    "sum_r_net": 1.784,
    "net_inr": 1923.24
   },
   "2022-11": {
    "trades": 8,
    "sum_r_net": 2.884,
    "net_inr": 2864.08
   },
   "2022-12": {
    "trades": 13,
    "sum_r_net": 5.261,
    "net_inr": 4934.23
   },
   "2023-01": {
    "trades": 10,
    "sum_r_net": -1.044,
    "net_inr": -880.07
   },
   "2023-02": {
    "trades": 11,
    "sum_r_net": -9.271,
    "net_inr": -9141.85
   },
   "2023-03": {
    "trades": 9,
    "sum_r_net": -2.223,
    "net_inr": -2070.12
   },
   "2023-04": {
    "trades": 10,
    "sum_r_net": -3.461,
    "net_inr": -3331.03
   },
   "2023-05": {
    "trades": 7,
    "sum_r_net": 1.424,
    "net_inr": 1337.39
   },
   "2023-06": {
    "trades": 11,
    "sum_r_net": 8.989,
    "net_inr": 8857.77
   },
   "2023-07": {
    "trades": 11,
    "sum_r_net": 9.165,
    "net_inr": 8874.74
   },
   "2023-08": {
    "trades": 14,
    "sum_r_net": -0.103,
    "net_inr": -214.92
   },
   "2023-09": {
    "trades": 9,
    "sum_r_net": 6.064,
    "net_inr": 5924.6
   },
   "2023-10": {
    "trades": 12,
    "sum_r_net": 5.119,
    "net_inr": 4886.64
   },
   "2023-11": {
    "trades": 14,
    "sum_r_net": -8.945,
    "net_inr": -8324.92
   },
   "2023-12": {
    "trades": 14,
    "sum_r_net": 19.768,
    "net_inr": 18479.13
   },
   "2024-01": {
    "trades": 12,
    "sum_r_net": 2.424,
    "net_inr": 2029.35
   },
   "2024-02": {
    "trades": 14,
    "sum_r_net": 2.317,
    "net_inr": 1970.12
   },
   "2024-03": {
    "trades": 15,
    "sum_r_net": 4.22,
    "net_inr": 4036.44
   },
   "2024-04": {
    "trades": 10,
    "sum_r_net": -0.526,
    "net_inr": -573.53
   },
   "2024-05": {
    "trades": 15,
    "sum_r_net": 3.148,
    "net_inr": 2911.34
   },
   "2024-06": {
    "trades": 10,
    "sum_r_net": 2.648,
    "net_inr": 1773.01
   },
   "2024-07": {
    "trades": 10,
    "sum_r_net": 1.871,
    "net_inr": 1781.01
   },
   "2024-08": {
    "trades": 15,
    "sum_r_net": 2.265,
    "net_inr": 2266.89
   },
   "2024-09": {
    "trades": 12,
    "sum_r_net": 4.215,
    "net_inr": 3842.1
   },
   "2024-10": {
    "trades": 11,
    "sum_r_net": -1.139,
    "net_inr": -1222.61
   },
   "2024-11": {
    "trades": 13,
    "sum_r_net": -8.503,
    "net_inr": -7549.52
   },
   "2024-12": {
    "trades": 10,
    "sum_r_net": -3.54,
    "net_inr": -3080.58
   },
   "2025-01": {
    "trades": 8,
    "sum_r_net": 4.887,
    "net_inr": 4363.5
   },
   "2025-02": {
    "trades": 11,
    "sum_r_net": -14.356,
    "net_inr": -11757.31
   },
   "2025-03": {
    "trades": 7,
    "sum_r_net": -8.577,
    "net_inr": -8175.33
   },
   "2025-04": {
    "trades": 3,
    "sum_r_net": -0.955,
    "net_inr": -897.68
   },
   "2025-05": {
    "trades": 8,
    "sum_r_net": 0.812,
    "net_inr": 708.73
   },
   "2025-06": {
    "trades": 9,
    "sum_r_net": 2.072,
    "net_inr": 1823.83
   },
   "2025-07": {
    "trades": 7,
    "sum_r_net": 5.879,
    "net_inr": 5698.43
   },
   "2025-08": {
    "trades": 11,
    "sum_r_net": -2.834,
    "net_inr": -2686.0
   },
   "2025-09": {
    "trades": 11,
    "sum_r_net": 1.632,
    "net_inr": 1806.61
   },
   "2025-10": {
    "trades": 24,
    "sum_r_net": 13.914,
    "net_inr": 13162.07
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
  "values_compared": 2880487,
  "engine_trades_compared": 7470
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
