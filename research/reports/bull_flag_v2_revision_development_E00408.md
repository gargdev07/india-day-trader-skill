# bull_flag@2: revision_development stage

Experiment E00408, 2026-12-12. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 5239 | yes |
| average net R | > 0.0 | -0.0516 | **no** |
| profit factor (net) | >= 1.1 | 0.871 | **no** |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 5239,
 "win_rate": 0.4438,
 "avg_r": 0.0058,
 "avg_r_net": -0.0516,
 "sum_r_net": -270.12,
 "profit_factor": 0.871,
 "max_drawdown_r": 424.06,
 "net_inr": -264100.97,
 "costs_inr": 291122.94,
 "avg_hold_days": 5.0,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 735,
   "avg_r_net": 0.129
  },
  "2021": {
   "trades": 1090,
   "avg_r_net": -0.0909
  },
  "2022": {
   "trades": 922,
   "avg_r_net": -0.1293
  },
  "2023": {
   "trades": 844,
   "avg_r_net": 0.0477
  },
  "2024": {
   "trades": 1021,
   "avg_r_net": -0.1192
  },
  "2025": {
   "trades": 627,
   "avg_r_net": -0.1039
  }
 },
 "performance": {
  "trades": 5239,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.783,
  "sortino": -0.919,
  "recovery_factor": -0.637,
  "worst_trade_r": -3.9499,
  "tail_loss_5pct_r": -1.257,
  "worst_month_r": -53.941,
  "round_trips_per_year": 981.8,
  "turnover_inr_per_year": 36457984.0,
  "cost_to_gross_profit": 0.1524,
  "cost_to_total_gross": 10.7736,
  "exposure": 0.961,
  "avg_open_positions": 16.123,
  "max_consecutive_losses": 49,
  "positive_months": 0.4219,
  "monthly": {
   "2020-07": {
    "trades": 110,
    "sum_r_net": 37.667,
    "net_inr": 36743.02
   },
   "2020-08": {
    "trades": 149,
    "sum_r_net": 7.707,
    "net_inr": 7690.26
   },
   "2020-09": {
    "trades": 76,
    "sum_r_net": -11.594,
    "net_inr": -11413.41
   },
   "2020-10": {
    "trades": 90,
    "sum_r_net": 4.186,
    "net_inr": 4277.06
   },
   "2020-11": {
    "trades": 106,
    "sum_r_net": 35.641,
    "net_inr": 35160.87
   },
   "2020-12": {
    "trades": 193,
    "sum_r_net": 12.415,
    "net_inr": 11977.62
   },
   "2021-01": {
    "trades": 142,
    "sum_r_net": -53.941,
    "net_inr": -53341.66
   },
   "2021-02": {
    "trades": 106,
    "sum_r_net": -19.268,
    "net_inr": -18601.58
   },
   "2021-03": {
    "trades": 100,
    "sum_r_net": -15.416,
    "net_inr": -15396.3
   },
   "2021-04": {
    "trades": 41,
    "sum_r_net": 4.681,
    "net_inr": 4750.88
   },
   "2021-05": {
    "trades": 123,
    "sum_r_net": 24.487,
    "net_inr": 24415.24
   },
   "2021-06": {
    "trades": 134,
    "sum_r_net": 4.256,
    "net_inr": 3902.72
   },
   "2021-07": {
    "trades": 65,
    "sum_r_net": 2.998,
    "net_inr": 3090.82
   },
   "2021-08": {
    "trades": 69,
    "sum_r_net": -18.879,
    "net_inr": -18836.29
   },
   "2021-09": {
    "trades": 127,
    "sum_r_net": 4.229,
    "net_inr": 4649.91
   },
   "2021-10": {
    "trades": 99,
    "sum_r_net": 9.529,
    "net_inr": 9607.59
   },
   "2021-11": {
    "trades": 65,
    "sum_r_net": -25.463,
    "net_inr": -25322.21
   },
   "2021-12": {
    "trades": 28,
    "sum_r_net": -9.529,
    "net_inr": -9240.54
   },
   "2022-01": {
    "trades": 109,
    "sum_r_net": -43.268,
    "net_inr": -42459.37
   },
   "2022-02": {
    "trades": 37,
    "sum_r_net": -22.284,
    "net_inr": -21148.85
   },
   "2022-03": {
    "trades": 53,
    "sum_r_net": 2.56,
    "net_inr": 2456.21
   },
   "2022-04": {
    "trades": 180,
    "sum_r_net": 20.275,
    "net_inr": 19676.37
   },
   "2022-05": {
    "trades": 14,
    "sum_r_net": -9.937,
    "net_inr": -9720.6
   },
   "2022-06": {
    "trades": 57,
    "sum_r_net": -30.229,
    "net_inr": -29745.4
   },
   "2022-07": {
    "trades": 86,
    "sum_r_net": 11.155,
    "net_inr": 10790.58
   },
   "2022-08": {
    "trades": 141,
    "sum_r_net": -2.418,
    "net_inr": -2281.06
   },
   "2022-09": {
    "trades": 77,
    "sum_r_net": -23.2,
    "net_inr": -22579.99
   },
   "2022-10": {
    "trades": 31,
    "sum_r_net": 1.124,
    "net_inr": 1279.52
   },
   "2022-11": {
    "trades": 81,
    "sum_r_net": -7.009,
    "net_inr": -6265.59
   },
   "2022-12": {
    "trades": 58,
    "sum_r_net": -13.975,
    "net_inr": -13300.24
   },
   "2023-01": {
    "trades": 34,
    "sum_r_net": -7.828,
    "net_inr": -7751.57
   },
   "2023-02": {
    "trades": 34,
    "sum_r_net": -11.101,
    "net_inr": -10684.55
   },
   "2023-03": {
    "trades": 34,
    "sum_r_net": -11.272,
    "net_inr": -11143.63
   },
   "2023-04": {
    "trades": 44,
    "sum_r_net": 15.869,
    "net_inr": 15636.09
   },
   "2023-05": {
    "trades": 114,
    "sum_r_net": 12.242,
    "net_inr": 12121.81
   },
   "2023-06": {
    "trades": 77,
    "sum_r_net": 18.078,
    "net_inr": 17913.56
   },
   "2023-07": {
    "trades": 82,
    "sum_r_net": 14.081,
    "net_inr": 14036.64
   },
   "2023-08": {
    "trades": 91,
    "sum_r_net": -0.859,
    "net_inr": -924.24
   },
   "2023-09": {
    "trades": 85,
    "sum_r_net": -29.481,
    "net_inr": -28801.08
   },
   "2023-10": {
    "trades": 32,
    "sum_r_net": -6.163,
    "net_inr": -6007.49
   },
   "2023-11": {
    "trades": 74,
    "sum_r_net": 27.369,
    "net_inr": 26655.54
   },
   "2023-12": {
    "trades": 124,
    "sum_r_net": 18.369,
    "net_inr": 17888.21
   },
   "2024-01": {
    "trades": 123,
    "sum_r_net": -4.115,
    "net_inr": -3407.14
   },
   "2024-02": {
    "trades": 103,
    "sum_r_net": -23.897,
    "net_inr": -23637.96
   },
   "2024-03": {
    "trades": 40,
    "sum_r_net": -16.603,
    "net_inr": -16374.65
   },
   "2024-04": {
    "trades": 149,
    "sum_r_net": 12.089,
    "net_inr": 10971.23
   },
   "2024-05": {
    "trades": 71,
    "sum_r_net": -9.433,
    "net_inr": -9191.79
   },
   "2024-06": {
    "trades": 106,
    "sum_r_net": -18.454,
    "net_inr": -18378.54
   },
   "2024-07": {
    "trades": 142,
    "sum_r_net": 14.615,
    "net_inr": 13608.58
   },
   "2024-08": {
    "trades": 43,
    "sum_r_net": -5.318,
    "net_inr": -5219.27
   },
   "2024-09": {
    "trades": 80,
    "sum_r_net": -0.68,
    "net_inr": 487.6
   },
   "2024-10": {
    "trades": 44,
    "sum_r_net": -30.413,
    "net_inr": -29141.75
   },
   "2024-11": {
    "trades": 24,
    "sum_r_net": 4.535,
    "net_inr": 4179.21
   },
   "2024-12": {
    "trades": 112,
    "sum_r_net": -42.267,
    "net_inr": -42956.92
   },
   "2025-01": {
    "trades": 17,
    "sum_r_net": -10.015,
    "net_inr": -9354.95
   },
   "2025-02": {
    "trades": 26,
    "sum_r_net": -9.722,
    "net_inr": -9181.16
   },
   "2025-03": {
    "trades": 22,
    "sum_r_net": 12.725,
    "net_inr": 12204.85
   },
   "2025-04": {
    "trades": 101,
    "sum_r_net": -19.861,
    "net_inr": -19397.45
   },
   "2025-05": {
    "trades": 177,
    "sum_r_net": -36.627,
    "net_inr": -36631.66
   },
   "2025-06": {
    "trades": 103,
    "sum_r_net": 10.248,
    "net_inr": 10368.7
   },
   "2025-07": {
    "trades": 51,
    "sum_r_net": -9.495,
    "net_inr": -9578.12
   },
   "2025-08": {
    "trades": 16,
    "sum_r_net": -1.685,
    "net_inr": -1775.3
   },
   "2025-09": {
    "trades": 64,
    "sum_r_net": 0.656,
    "net_inr": 688.61
   },
   "2025-10": {
    "trades": 53,
    "sum_r_net": -2.21,
    "net_inr": -2137.96
   }
  }
 },
 "skipped_entries": {
  "total": 117,
  "by_reason": {
   "below 1 share by risk or capital": 117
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
  "checked": 5239,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 5239,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "bull_flag@2",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 731,
  "values_compared": 2234264,
  "engine_trades_compared": 57586
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
