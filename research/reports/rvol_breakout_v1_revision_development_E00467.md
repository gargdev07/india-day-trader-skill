# rvol_breakout@1: revision_development stage

Experiment E00467, 2026-12-12. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 3489 | yes |
| average net R | > 0.0 | -0.0303 | **no** |
| profit factor (net) | >= 1.1 | 0.947 | **no** |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 3489,
 "win_rate": 0.4076,
 "avg_r": 0.0334,
 "avg_r_net": -0.0303,
 "sum_r_net": -105.62,
 "profit_factor": 0.947,
 "max_drawdown_r": 231.04,
 "net_inr": -105774.01,
 "costs_inr": 216020.86,
 "avg_hold_days": 7.4,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 429,
   "avg_r_net": -0.0081
  },
  "2021": {
   "trades": 705,
   "avg_r_net": 0.1365
  },
  "2022": {
   "trades": 551,
   "avg_r_net": -0.1165
  },
  "2023": {
   "trades": 776,
   "avg_r_net": 0.0308
  },
  "2024": {
   "trades": 640,
   "avg_r_net": -0.105
  },
  "2025": {
   "trades": 388,
   "avg_r_net": -0.2342
  }
 },
 "performance": {
  "trades": 3489,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.379,
  "sortino": -0.52,
  "recovery_factor": -0.457,
  "worst_trade_r": -3.7034,
  "tail_loss_5pct_r": -1.3405,
  "worst_month_r": -41.487,
  "round_trips_per_year": 653.9,
  "turnover_inr_per_year": 29534187.0,
  "cost_to_gross_profit": 0.1119,
  "cost_to_total_gross": 1.9594,
  "exposure": 0.9944,
  "avg_open_positions": 15.071,
  "max_consecutive_losses": 40,
  "positive_months": 0.4062,
  "monthly": {
   "2020-07": {
    "trades": 60,
    "sum_r_net": -5.751,
    "net_inr": -5346.48
   },
   "2020-08": {
    "trades": 119,
    "sum_r_net": -9.864,
    "net_inr": -9546.95
   },
   "2020-09": {
    "trades": 42,
    "sum_r_net": -12.706,
    "net_inr": -12532.9
   },
   "2020-10": {
    "trades": 35,
    "sum_r_net": -2.077,
    "net_inr": -2225.4
   },
   "2020-11": {
    "trades": 75,
    "sum_r_net": 29.282,
    "net_inr": 28607.66
   },
   "2020-12": {
    "trades": 88,
    "sum_r_net": -13.308,
    "net_inr": -12858.48
   },
   "2021-01": {
    "trades": 56,
    "sum_r_net": 15.811,
    "net_inr": 15835.32
   },
   "2021-02": {
    "trades": 71,
    "sum_r_net": 29.058,
    "net_inr": 28451.48
   },
   "2021-03": {
    "trades": 32,
    "sum_r_net": -2.544,
    "net_inr": -2040.57
   },
   "2021-04": {
    "trades": 40,
    "sum_r_net": 16.886,
    "net_inr": 16926.66
   },
   "2021-05": {
    "trades": 65,
    "sum_r_net": 4.48,
    "net_inr": 3860.96
   },
   "2021-06": {
    "trades": 79,
    "sum_r_net": 6.023,
    "net_inr": 6370.93
   },
   "2021-07": {
    "trades": 84,
    "sum_r_net": 10.322,
    "net_inr": 9657.75
   },
   "2021-08": {
    "trades": 70,
    "sum_r_net": -6.236,
    "net_inr": -6615.11
   },
   "2021-09": {
    "trades": 85,
    "sum_r_net": 20.595,
    "net_inr": 20101.98
   },
   "2021-10": {
    "trades": 64,
    "sum_r_net": 15.004,
    "net_inr": 14964.81
   },
   "2021-11": {
    "trades": 36,
    "sum_r_net": -11.952,
    "net_inr": -11814.67
   },
   "2021-12": {
    "trades": 22,
    "sum_r_net": 2.542,
    "net_inr": 2623.48
   },
   "2022-01": {
    "trades": 82,
    "sum_r_net": -10.752,
    "net_inr": -10279.75
   },
   "2022-02": {
    "trades": 25,
    "sum_r_net": -9.31,
    "net_inr": -9004.62
   },
   "2022-03": {
    "trades": 27,
    "sum_r_net": -5.797,
    "net_inr": -5476.68
   },
   "2022-04": {
    "trades": 62,
    "sum_r_net": 4.386,
    "net_inr": 4500.85
   },
   "2022-05": {
    "trades": 16,
    "sum_r_net": -15.81,
    "net_inr": -15481.0
   },
   "2022-06": {
    "trades": 18,
    "sum_r_net": -12.915,
    "net_inr": -12903.25
   },
   "2022-07": {
    "trades": 41,
    "sum_r_net": 12.941,
    "net_inr": 12203.97
   },
   "2022-08": {
    "trades": 100,
    "sum_r_net": 16.27,
    "net_inr": 15709.29
   },
   "2022-09": {
    "trades": 55,
    "sum_r_net": 0.833,
    "net_inr": 624.75
   },
   "2022-10": {
    "trades": 15,
    "sum_r_net": -0.004,
    "net_inr": 59.53
   },
   "2022-11": {
    "trades": 66,
    "sum_r_net": -17.063,
    "net_inr": -15711.8
   },
   "2022-12": {
    "trades": 53,
    "sum_r_net": -19.554,
    "net_inr": -18752.51
   },
   "2023-01": {
    "trades": 33,
    "sum_r_net": -11.169,
    "net_inr": -10840.15
   },
   "2023-02": {
    "trades": 35,
    "sum_r_net": -22.268,
    "net_inr": -21930.8
   },
   "2023-03": {
    "trades": 29,
    "sum_r_net": -13.673,
    "net_inr": -13505.24
   },
   "2023-04": {
    "trades": 33,
    "sum_r_net": 2.558,
    "net_inr": 2461.73
   },
   "2023-05": {
    "trades": 70,
    "sum_r_net": 18.024,
    "net_inr": 17189.34
   },
   "2023-06": {
    "trades": 78,
    "sum_r_net": 29.618,
    "net_inr": 28891.91
   },
   "2023-07": {
    "trades": 87,
    "sum_r_net": -1.734,
    "net_inr": -1515.79
   },
   "2023-08": {
    "trades": 74,
    "sum_r_net": -15.02,
    "net_inr": -14941.39
   },
   "2023-09": {
    "trades": 81,
    "sum_r_net": 0.971,
    "net_inr": 58.06
   },
   "2023-10": {
    "trades": 43,
    "sum_r_net": -20.588,
    "net_inr": -19840.73
   },
   "2023-11": {
    "trades": 54,
    "sum_r_net": 20.679,
    "net_inr": 20308.09
   },
   "2023-12": {
    "trades": 133,
    "sum_r_net": 26.227,
    "net_inr": 25526.74
   },
   "2024-01": {
    "trades": 83,
    "sum_r_net": 7.071,
    "net_inr": 6252.36
   },
   "2024-02": {
    "trades": 54,
    "sum_r_net": 26.549,
    "net_inr": 25884.15
   },
   "2024-03": {
    "trades": 26,
    "sum_r_net": -13.038,
    "net_inr": -12623.11
   },
   "2024-04": {
    "trades": 52,
    "sum_r_net": 2.591,
    "net_inr": 2425.14
   },
   "2024-05": {
    "trades": 88,
    "sum_r_net": -9.561,
    "net_inr": -10351.77
   },
   "2024-06": {
    "trades": 60,
    "sum_r_net": -13.516,
    "net_inr": -13600.59
   },
   "2024-07": {
    "trades": 72,
    "sum_r_net": 8.573,
    "net_inr": 8027.75
   },
   "2024-08": {
    "trades": 52,
    "sum_r_net": -7.599,
    "net_inr": -7968.75
   },
   "2024-09": {
    "trades": 57,
    "sum_r_net": 2.672,
    "net_inr": 2050.48
   },
   "2024-10": {
    "trades": 44,
    "sum_r_net": -41.487,
    "net_inr": -40386.53
   },
   "2024-11": {
    "trades": 18,
    "sum_r_net": -9.012,
    "net_inr": -8662.64
   },
   "2024-12": {
    "trades": 54,
    "sum_r_net": -8.982,
    "net_inr": -9364.31
   },
   "2025-01": {
    "trades": 20,
    "sum_r_net": -13.34,
    "net_inr": -12255.64
   },
   "2025-02": {
    "trades": 25,
    "sum_r_net": -21.014,
    "net_inr": -19905.67
   },
   "2025-03": {
    "trades": 16,
    "sum_r_net": -2.351,
    "net_inr": -2214.57
   },
   "2025-04": {
    "trades": 34,
    "sum_r_net": -24.177,
    "net_inr": -23788.15
   },
   "2025-05": {
    "trades": 56,
    "sum_r_net": -5.812,
    "net_inr": -5563.77
   },
   "2025-06": {
    "trades": 56,
    "sum_r_net": -23.622,
    "net_inr": -22671.87
   },
   "2025-07": {
    "trades": 58,
    "sum_r_net": -5.648,
    "net_inr": -6594.46
   },
   "2025-08": {
    "trades": 25,
    "sum_r_net": -7.483,
    "net_inr": -7326.25
   },
   "2025-09": {
    "trades": 61,
    "sum_r_net": -0.875,
    "net_inr": -955.92
   },
   "2025-10": {
    "trades": 45,
    "sum_r_net": 12.026,
    "net_inr": 12049.09
   }
  }
 },
 "skipped_entries": {
  "total": 44,
  "by_reason": {
   "below 1 share by risk or capital": 44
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
  "checked": 3489,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 3489,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "rvol_breakout@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 744,
  "values_compared": 4565162,
  "engine_trades_compared": 37788
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
