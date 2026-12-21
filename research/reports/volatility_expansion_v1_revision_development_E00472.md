# volatility_expansion@1: revision_development stage

Experiment E00472, 2026-12-12. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 10587 | yes |
| average net R | > 0.0 | -0.0417 | **no** |
| profit factor (net) | >= 1.1 | 0.921 | **no** |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 10587,
 "win_rate": 0.4256,
 "avg_r": 0.0442,
 "avg_r_net": -0.0417,
 "sum_r_net": -441.47,
 "profit_factor": 0.921,
 "max_drawdown_r": 635.74,
 "net_inr": -423719.63,
 "costs_inr": 889376.5,
 "avg_hold_days": 3.9,
 "data_ended": 1,
 "by_year": {
  "2020": {
   "trades": 1077,
   "avg_r_net": 0.0494
  },
  "2021": {
   "trades": 1991,
   "avg_r_net": -0.07
  },
  "2022": {
   "trades": 1918,
   "avg_r_net": -0.1271
  },
  "2023": {
   "trades": 2049,
   "avg_r_net": -0.0223
  },
  "2024": {
   "trades": 1909,
   "avg_r_net": 0.0184
  },
  "2025": {
   "trades": 1643,
   "avg_r_net": -0.0614
  }
 },
 "performance": {
  "trades": 10587,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.548,
  "sortino": -0.689,
  "recovery_factor": -0.694,
  "worst_trade_r": -5.8967,
  "tail_loss_5pct_r": -1.3679,
  "worst_month_r": -97.694,
  "round_trips_per_year": 1984.0,
  "turnover_inr_per_year": 133977718.0,
  "cost_to_gross_profit": 0.162,
  "cost_to_total_gross": 1.9099,
  "exposure": 0.9785,
  "avg_open_positions": 26.809,
  "max_consecutive_losses": 43,
  "positive_months": 0.4375,
  "monthly": {
   "2020-07": {
    "trades": 186,
    "sum_r_net": -0.369,
    "net_inr": 714.85
   },
   "2020-08": {
    "trades": 184,
    "sum_r_net": 19.998,
    "net_inr": 21459.33
   },
   "2020-09": {
    "trades": 113,
    "sum_r_net": -24.272,
    "net_inr": -23474.6
   },
   "2020-10": {
    "trades": 190,
    "sum_r_net": -0.643,
    "net_inr": -100.97
   },
   "2020-11": {
    "trades": 213,
    "sum_r_net": 45.079,
    "net_inr": 43974.97
   },
   "2020-12": {
    "trades": 134,
    "sum_r_net": -21.66,
    "net_inr": -20950.52
   },
   "2021-01": {
    "trades": 197,
    "sum_r_net": 52.097,
    "net_inr": 51766.72
   },
   "2021-02": {
    "trades": 154,
    "sum_r_net": -22.477,
    "net_inr": -22173.79
   },
   "2021-03": {
    "trades": 145,
    "sum_r_net": -11.047,
    "net_inr": -10457.4
   },
   "2021-04": {
    "trades": 149,
    "sum_r_net": -43.869,
    "net_inr": -43559.59
   },
   "2021-05": {
    "trades": 206,
    "sum_r_net": 14.859,
    "net_inr": 16076.31
   },
   "2021-06": {
    "trades": 151,
    "sum_r_net": 17.187,
    "net_inr": 17509.82
   },
   "2021-07": {
    "trades": 175,
    "sum_r_net": -22.844,
    "net_inr": -23074.32
   },
   "2021-08": {
    "trades": 116,
    "sum_r_net": -49.209,
    "net_inr": -48329.19
   },
   "2021-09": {
    "trades": 212,
    "sum_r_net": 9.043,
    "net_inr": 9985.71
   },
   "2021-10": {
    "trades": 146,
    "sum_r_net": -8.491,
    "net_inr": -8033.99
   },
   "2021-11": {
    "trades": 164,
    "sum_r_net": -16.059,
    "net_inr": -16535.02
   },
   "2021-12": {
    "trades": 174,
    "sum_r_net": -55.004,
    "net_inr": -53523.59
   },
   "2022-01": {
    "trades": 140,
    "sum_r_net": 44.4,
    "net_inr": 43902.58
   },
   "2022-02": {
    "trades": 131,
    "sum_r_net": -90.049,
    "net_inr": -87512.56
   },
   "2022-03": {
    "trades": 181,
    "sum_r_net": 17.421,
    "net_inr": 16617.84
   },
   "2022-04": {
    "trades": 150,
    "sum_r_net": 20.993,
    "net_inr": 21551.68
   },
   "2022-05": {
    "trades": 149,
    "sum_r_net": -87.296,
    "net_inr": -85471.86
   },
   "2022-06": {
    "trades": 153,
    "sum_r_net": -72.647,
    "net_inr": -70881.91
   },
   "2022-07": {
    "trades": 224,
    "sum_r_net": 31.594,
    "net_inr": 30503.78
   },
   "2022-08": {
    "trades": 172,
    "sum_r_net": -10.377,
    "net_inr": -10120.17
   },
   "2022-09": {
    "trades": 141,
    "sum_r_net": 6.317,
    "net_inr": 6652.97
   },
   "2022-10": {
    "trades": 193,
    "sum_r_net": -27.306,
    "net_inr": -27421.15
   },
   "2022-11": {
    "trades": 158,
    "sum_r_net": 16.323,
    "net_inr": 16946.77
   },
   "2022-12": {
    "trades": 132,
    "sum_r_net": -46.719,
    "net_inr": -46134.31
   },
   "2023-01": {
    "trades": 185,
    "sum_r_net": -82.115,
    "net_inr": -82013.41
   },
   "2023-02": {
    "trades": 132,
    "sum_r_net": -47.173,
    "net_inr": -46450.01
   },
   "2023-03": {
    "trades": 162,
    "sum_r_net": -61.573,
    "net_inr": -60423.83
   },
   "2023-04": {
    "trades": 164,
    "sum_r_net": 61.211,
    "net_inr": 60448.27
   },
   "2023-05": {
    "trades": 202,
    "sum_r_net": 66.448,
    "net_inr": 65596.27
   },
   "2023-06": {
    "trades": 181,
    "sum_r_net": -5.575,
    "net_inr": -5757.35
   },
   "2023-07": {
    "trades": 181,
    "sum_r_net": 18.551,
    "net_inr": 18715.76
   },
   "2023-08": {
    "trades": 185,
    "sum_r_net": -47.376,
    "net_inr": -47346.34
   },
   "2023-09": {
    "trades": 145,
    "sum_r_net": -33.853,
    "net_inr": -33686.6
   },
   "2023-10": {
    "trades": 136,
    "sum_r_net": -47.495,
    "net_inr": -47063.83
   },
   "2023-11": {
    "trades": 208,
    "sum_r_net": 67.012,
    "net_inr": 66301.5
   },
   "2023-12": {
    "trades": 150,
    "sum_r_net": 34.862,
    "net_inr": 33981.87
   },
   "2024-01": {
    "trades": 197,
    "sum_r_net": -16.167,
    "net_inr": -15290.24
   },
   "2024-02": {
    "trades": 181,
    "sum_r_net": -18.247,
    "net_inr": -17367.54
   },
   "2024-03": {
    "trades": 104,
    "sum_r_net": -18.394,
    "net_inr": -18186.76
   },
   "2024-04": {
    "trades": 212,
    "sum_r_net": 96.078,
    "net_inr": 93846.55
   },
   "2024-05": {
    "trades": 218,
    "sum_r_net": 69.823,
    "net_inr": 69668.38
   },
   "2024-06": {
    "trades": 138,
    "sum_r_net": 12.77,
    "net_inr": 11232.51
   },
   "2024-07": {
    "trades": 136,
    "sum_r_net": 9.602,
    "net_inr": 9530.53
   },
   "2024-08": {
    "trades": 218,
    "sum_r_net": -52.844,
    "net_inr": -50905.84
   },
   "2024-09": {
    "trades": 128,
    "sum_r_net": 7.141,
    "net_inr": 7217.32
   },
   "2024-10": {
    "trades": 111,
    "sum_r_net": -72.442,
    "net_inr": -70161.26
   },
   "2024-11": {
    "trades": 121,
    "sum_r_net": 7.871,
    "net_inr": 7508.2
   },
   "2024-12": {
    "trades": 186,
    "sum_r_net": 16.704,
    "net_inr": 17211.0
   },
   "2025-01": {
    "trades": 163,
    "sum_r_net": -57.102,
    "net_inr": -56853.57
   },
   "2025-02": {
    "trades": 176,
    "sum_r_net": -97.694,
    "net_inr": -95334.0
   },
   "2025-03": {
    "trades": 161,
    "sum_r_net": 73.209,
    "net_inr": 71291.02
   },
   "2025-04": {
    "trades": 187,
    "sum_r_net": 39.302,
    "net_inr": 38240.46
   },
   "2025-05": {
    "trades": 177,
    "sum_r_net": 11.679,
    "net_inr": 12256.62
   },
   "2025-06": {
    "trades": 155,
    "sum_r_net": -14.42,
    "net_inr": -14281.14
   },
   "2025-07": {
    "trades": 178,
    "sum_r_net": -50.089,
    "net_inr": -49337.36
   },
   "2025-08": {
    "trades": 130,
    "sum_r_net": -0.997,
    "net_inr": -1216.31
   },
   "2025-09": {
    "trades": 159,
    "sum_r_net": 11.637,
    "net_inr": 12058.34
   },
   "2025-10": {
    "trades": 187,
    "sum_r_net": -6.792,
    "net_inr": -7057.23
   }
  }
 },
 "skipped_entries": {
  "total": 67,
  "by_reason": {
   "below 1 share by risk or capital": 67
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
  "checked": 10587,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 10587,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "volatility_expansion@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 757,
  "values_compared": 2383266,
  "engine_trades_compared": 109318
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
