# mom2_residual@1: holdout stage

Experiment E00353, 2026-11-20. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 20 | 158 | yes |
| average net R | > 0 | -0.0824 | **no** |
| costs x1.5 | avg net R > 0 | -0.102 | **no** |

```json
{
 "base": {
  "trades": 158,
  "win_rate": 0.4747,
  "avg_r": -0.0434,
  "avg_r_net": -0.0824,
  "sum_r_net": -13.03,
  "profit_factor": 0.784,
  "max_drawdown_r": 24.67,
  "net_inr": -10198.15,
  "costs_inr": 5670.46,
  "avg_hold_days": 30.2,
  "data_ended": 12,
  "by_year": {
   "2025": {
    "trades": 27,
    "avg_r_net": -0.2094
   },
   "2026": {
    "trades": 131,
    "avg_r_net": -0.0563
   }
  },
  "performance": {
   "trades": 158,
   "period": [
    "2025-11-01",
    "2026-10-30"
   ],
   "sharpe": -0.485,
   "sortino": -0.72,
   "recovery_factor": -0.528,
   "worst_trade_r": -3.3881,
   "tail_loss_5pct_r": -2.0534,
   "worst_month_r": -10.946,
   "round_trips_per_year": 158.5,
   "turnover_inr_per_year": 2928365.0,
   "cost_to_gross_profit": 0.1212,
   "cost_to_total_gross": null,
   "exposure": 0.989,
   "avg_open_positions": 13.533,
   "max_consecutive_losses": 9,
   "positive_months": 0.25,
   "monthly": {
    "2025-11": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2025-12": {
     "trades": 12,
     "sum_r_net": -1.135,
     "net_inr": -1012.32
    },
    "2026-01": {
     "trades": 14,
     "sum_r_net": -1.131,
     "net_inr": -1085.1
    },
    "2026-02": {
     "trades": 10,
     "sum_r_net": -7.723,
     "net_inr": -5270.46
    },
    "2026-03": {
     "trades": 14,
     "sum_r_net": -9.585,
     "net_inr": -8950.81
    },
    "2026-04": {
     "trades": 15,
     "sum_r_net": -4.67,
     "net_inr": -4342.99
    },
    "2026-05": {
     "trades": 13,
     "sum_r_net": 13.24,
     "net_inr": 12692.85
    },
    "2026-06": {
     "trades": 13,
     "sum_r_net": -2.24,
     "net_inr": -1918.29
    },
    "2026-07": {
     "trades": 14,
     "sum_r_net": 3.731,
     "net_inr": 3258.14
    },
    "2026-08": {
     "trades": 15,
     "sum_r_net": 12.561,
     "net_inr": 10945.34
    },
    "2026-09": {
     "trades": 14,
     "sum_r_net": -5.128,
     "net_inr": -4954.86
    },
    "2026-10": {
     "trades": 24,
     "sum_r_net": -10.946,
     "net_inr": -9559.65
    }
   }
  }
 },
 "stressed": {
  "trades": 158,
  "win_rate": 0.4684,
  "avg_r": -0.0434,
  "avg_r_net": -0.102,
  "sum_r_net": -16.11,
  "profit_factor": 0.739,
  "max_drawdown_r": 25.84,
  "net_inr": -13033.28,
  "costs_inr": 8505.73,
  "avg_hold_days": 30.2,
  "data_ended": 12,
  "by_year": {
   "2025": {
    "trades": 27,
    "avg_r_net": -0.2288
   },
   "2026": {
    "trades": 131,
    "avg_r_net": -0.0759
   }
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- PAPER_APPROVED allows paper trading only (Phase 6+). Live trading stays disabled.
