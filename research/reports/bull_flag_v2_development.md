# bull_flag@2: development stage

Experiment E00268, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 5195 | yes |
| average net R | > 0.0 | -0.0515 | **no** |
| profit factor (net) | >= 1.1 | 0.871 | **no** |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 5195,
 "win_rate": 0.4435,
 "avg_r": 0.0058,
 "avg_r_net": -0.0515,
 "sum_r_net": -267.69,
 "profit_factor": 0.871,
 "max_drawdown_r": 414.25,
 "net_inr": -261342.12,
 "costs_inr": 288832.97,
 "avg_hold_days": 5.0,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 723,
   "avg_r_net": 0.1229
  },
  "2021": {
   "trades": 1082,
   "avg_r_net": -0.0909
  },
  "2022": {
   "trades": 920,
   "avg_r_net": -0.1273
  },
  "2023": {
   "trades": 835,
   "avg_r_net": 0.05
  },
  "2024": {
   "trades": 1014,
   "avg_r_net": -0.1185
  },
  "2025": {
   "trades": 621,
   "avg_r_net": -0.1009
  }
 },
 "performance": {
  "trades": 5195,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.785,
  "sortino": -0.92,
  "recovery_factor": -0.646,
  "worst_trade_r": -3.9499,
  "tail_loss_5pct_r": -1.2584,
  "worst_month_r": -53.878,
  "round_trips_per_year": 973.6,
  "turnover_inr_per_year": 36186658.0,
  "cost_to_gross_profit": 0.1525,
  "cost_to_total_gross": 10.5065,
  "exposure": 0.961,
  "avg_open_positions": 15.987,
  "max_consecutive_losses": 49,
  "positive_months": 0.4062,
  "monthly": {
   "2020-07": {
    "trades": 106,
    "sum_r_net": 35.347,
    "net_inr": 34454.6
   },
   "2020-08": {
    "trades": 146,
    "sum_r_net": 5.145,
    "net_inr": 5409.56
   },
   "2020-09": {
    "trades": 75,
    "sum_r_net": -12.893,
    "net_inr": -12696.77
   },
   "2020-10": {
    "trades": 88,
    "sum_r_net": 4.977,
    "net_inr": 5080.97
   },
   "2020-11": {
    "trades": 106,
    "sum_r_net": 35.641,
    "net_inr": 35160.87
   },
   "2020-12": {
    "trades": 191,
    "sum_r_net": 11.807,
    "net_inr": 11392.5
   },
   "2021-01": {
    "trades": 140,
    "sum_r_net": -53.878,
    "net_inr": -53248.9
   },
   "2021-02": {
    "trades": 105,
    "sum_r_net": -18.583,
    "net_inr": -17917.85
   },
   "2021-03": {
    "trades": 99,
    "sum_r_net": -17.358,
    "net_inr": -17266.41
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
    "trades": 132,
    "sum_r_net": 5.259,
    "net_inr": 4907.03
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
    "trades": 125,
    "sum_r_net": 5.153,
    "net_inr": 5546.33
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
    "sum_r_net": 2.559,
    "net_inr": 2455.91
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
    "trades": 139,
    "sum_r_net": -0.299,
    "net_inr": -200.59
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
    "trades": 33,
    "sum_r_net": -10.302,
    "net_inr": -10169.58
   },
   "2023-04": {
    "trades": 44,
    "sum_r_net": 15.869,
    "net_inr": 15636.09
   },
   "2023-05": {
    "trades": 111,
    "sum_r_net": 11.745,
    "net_inr": 11638.15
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
    "trades": 89,
    "sum_r_net": -1.459,
    "net_inr": -1520.79
   },
   "2023-09": {
    "trades": 84,
    "sum_r_net": -28.432,
    "net_inr": -27753.38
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
    "trades": 122,
    "sum_r_net": 18.94,
    "net_inr": 18445.3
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
    "trades": 141,
    "sum_r_net": 15.062,
    "net_inr": 14054.56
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
    "trades": 43,
    "sum_r_net": -29.911,
    "net_inr": -28643.51
   },
   "2024-11": {
    "trades": 24,
    "sum_r_net": 4.535,
    "net_inr": 4179.21
   },
   "2024-12": {
    "trades": 107,
    "sum_r_net": -41.594,
    "net_inr": -42338.39
   },
   "2025-01": {
    "trades": 16,
    "sum_r_net": -9.06,
    "net_inr": -8425.92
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
    "trades": 100,
    "sum_r_net": -18.809,
    "net_inr": -18364.37
   },
   "2025-05": {
    "trades": 174,
    "sum_r_net": -34.622,
    "net_inr": -34638.58
   },
   "2025-06": {
    "trades": 102,
    "sum_r_net": 8.325,
    "net_inr": 8465.51
   },
   "2025-07": {
    "trades": 51,
    "sum_r_net": -9.495,
    "net_inr": -9578.29
   },
   "2025-08": {
    "trades": 15,
    "sum_r_net": -1.386,
    "net_inr": -1477.76
   },
   "2025-09": {
    "trades": 64,
    "sum_r_net": -1.141,
    "net_inr": -1081.99
   },
   "2025-10": {
    "trades": 54,
    "sum_r_net": -0.34,
    "net_inr": -272.85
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
  "checked": 5195,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 5195,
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
  "cuts": 778,
  "values_compared": 2479224,
  "engine_trades_compared": 57106
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
