# mom2_lowvol@1: holdout stage

Experiment E00351, 2026-11-20. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 20 | 67 | yes |
| average net R | > 0 | 1.2738 | yes |
| costs x1.5 | avg net R > 0 | 1.2536 | yes |

```json
{
 "base": {
  "trades": 67,
  "win_rate": 0.4478,
  "avg_r": 1.3143,
  "avg_r_net": 1.2738,
  "sum_r_net": 85.34,
  "profit_factor": 3.502,
  "max_drawdown_r": 8.89,
  "net_inr": 80663.35,
  "costs_inr": 2488.18,
  "avg_hold_days": 74.6,
  "data_ended": 15,
  "by_year": {
   "2025": {
    "trades": 18,
    "avg_r_net": 2.9834
   },
   "2026": {
    "trades": 49,
    "avg_r_net": 0.6458
   }
  },
  "performance": {
   "trades": 67,
   "period": [
    "2025-11-01",
    "2026-10-30"
   ],
   "sharpe": 1.181,
   "sortino": 20.586,
   "recovery_factor": 9.598,
   "worst_trade_r": -3.0108,
   "tail_loss_5pct_r": -2.5527,
   "worst_month_r": -2.846,
   "round_trips_per_year": 67.2,
   "turnover_inr_per_year": 1322915.0,
   "cost_to_gross_profit": 0.0218,
   "cost_to_total_gross": 0.0299,
   "exposure": 0.9918,
   "avg_open_positions": 13.909,
   "max_consecutive_losses": 5,
   "positive_months": 0.5,
   "monthly": {
    "2025-11": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2025-12": {
     "trades": 5,
     "sum_r_net": -2.334,
     "net_inr": -2203.76
    },
    "2026-01": {
     "trades": 4,
     "sum_r_net": 1.311,
     "net_inr": 1342.73
    },
    "2026-02": {
     "trades": 5,
     "sum_r_net": -2.846,
     "net_inr": -2523.74
    },
    "2026-03": {
     "trades": 6,
     "sum_r_net": 0.619,
     "net_inr": 592.86
    },
    "2026-04": {
     "trades": 4,
     "sum_r_net": -1.563,
     "net_inr": -1526.03
    },
    "2026-05": {
     "trades": 8,
     "sum_r_net": -1.069,
     "net_inr": -1055.03
    },
    "2026-06": {
     "trades": 2,
     "sum_r_net": 4.702,
     "net_inr": 4576.64
    },
    "2026-07": {
     "trades": 3,
     "sum_r_net": 11.312,
     "net_inr": 8274.61
    },
    "2026-08": {
     "trades": 6,
     "sum_r_net": -0.239,
     "net_inr": -887.82
    },
    "2026-09": {
     "trades": 5,
     "sum_r_net": 3.261,
     "net_inr": 2611.03
    },
    "2026-10": {
     "trades": 19,
     "sum_r_net": 72.19,
     "net_inr": 71461.86
    }
   }
  }
 },
 "stressed": {
  "trades": 67,
  "win_rate": 0.4478,
  "avg_r": 1.3143,
  "avg_r_net": 1.2536,
  "sum_r_net": 83.99,
  "profit_factor": 3.413,
  "max_drawdown_r": 9.53,
  "net_inr": 79419.27,
  "costs_inr": 3732.26,
  "avg_hold_days": 74.6,
  "data_ended": 15,
  "by_year": {
   "2025": {
    "trades": 18,
    "avg_r_net": 2.9627
   },
   "2026": {
    "trades": 49,
    "avg_r_net": 0.6257
   }
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- PAPER_APPROVED allows paper trading only (Phase 6+). Live trading stays disabled.
