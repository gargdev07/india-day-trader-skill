# mom2_high52@1: holdout stage

Experiment E00349, 2026-11-20. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 20 | 128 | yes |
| average net R | > 0 | 0.1256 | yes |
| costs x1.5 | avg net R > 0 | 0.106 | yes |

```json
{
 "base": {
  "trades": 128,
  "win_rate": 0.4609,
  "avg_r": 0.1647,
  "avg_r_net": 0.1256,
  "sum_r_net": 16.07,
  "profit_factor": 1.304,
  "max_drawdown_r": 18.05,
  "net_inr": 15990.07,
  "costs_inr": 4638.36,
  "avg_hold_days": 37.8,
  "data_ended": 15,
  "by_year": {
   "2025": {
    "trades": 22,
    "avg_r_net": 0.2177
   },
   "2026": {
    "trades": 106,
    "avg_r_net": 0.1065
   }
  },
  "performance": {
   "trades": 128,
   "period": [
    "2025-11-01",
    "2026-10-30"
   ],
   "sharpe": 0.803,
   "sortino": 1.632,
   "recovery_factor": 0.891,
   "worst_trade_r": -2.8045,
   "tail_loss_5pct_r": -2.1352,
   "worst_month_r": -7.312,
   "round_trips_per_year": 128.4,
   "turnover_inr_per_year": 2414215.0,
   "cost_to_gross_profit": 0.0694,
   "cost_to_total_gross": 0.2249,
   "exposure": 0.9918,
   "avg_open_positions": 13.659,
   "max_consecutive_losses": 10,
   "positive_months": 0.5,
   "monthly": {
    "2025-11": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2025-12": {
     "trades": 8,
     "sum_r_net": 0.735,
     "net_inr": 692.49
    },
    "2026-01": {
     "trades": 12,
     "sum_r_net": 2.692,
     "net_inr": 2960.16
    },
    "2026-02": {
     "trades": 12,
     "sum_r_net": -5.19,
     "net_inr": -4567.73
    },
    "2026-03": {
     "trades": 7,
     "sum_r_net": -3.774,
     "net_inr": -3505.31
    },
    "2026-04": {
     "trades": 10,
     "sum_r_net": -7.312,
     "net_inr": -6040.42
    },
    "2026-05": {
     "trades": 10,
     "sum_r_net": 9.288,
     "net_inr": 8147.12
    },
    "2026-06": {
     "trades": 10,
     "sum_r_net": 12.419,
     "net_inr": 11620.41
    },
    "2026-07": {
     "trades": 12,
     "sum_r_net": 4.542,
     "net_inr": 4605.03
    },
    "2026-08": {
     "trades": 11,
     "sum_r_net": -0.941,
     "net_inr": -875.77
    },
    "2026-09": {
     "trades": 11,
     "sum_r_net": 4.83,
     "net_inr": 4418.43
    },
    "2026-10": {
     "trades": 25,
     "sum_r_net": -1.215,
     "net_inr": -1464.34
    }
   }
  }
 },
 "stressed": {
  "trades": 128,
  "win_rate": 0.4453,
  "avg_r": 0.1647,
  "avg_r_net": 0.106,
  "sum_r_net": 13.57,
  "profit_factor": 1.25,
  "max_drawdown_r": 18.59,
  "net_inr": 13670.88,
  "costs_inr": 6957.57,
  "avg_hold_days": 37.8,
  "data_ended": 15,
  "by_year": {
   "2025": {
    "trades": 22,
    "avg_r_net": 0.1982
   },
   "2026": {
    "trades": 106,
    "avg_r_net": 0.0869
   }
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- PAPER_APPROVED allows paper trading only (Phase 6+). Live trading stays disabled.
