# Research batch 2: published cross-sectional factors

Written and committed on 2026-11-10 **before any run of these strategies on any data**. Protocol v14.

**Why these.** Of 34 earlier strategies, the momentum family came closest. rs_momentum failed only PBO (0.373 against 0.30), and
momentum_12_1 passes development on the latest engine. These four are not tuned on those results. Each comes from published factor
research documented for Indian stocks, with its source's default settings: one-year windows, skip the last month, monthly rebalance,
10 holdings. Each shares momentum_12_1's execution: the first session of each month with the Nifty 50 above its 200-day average,
liquid200 point-in-time universe, buy at the next open, sell at the next month's first open or at a 3 × ATR(14) stop.

| id | rule | source |
| --- | --- | --- |
| lowvol_momentum | top 30 % by 12-1 return (stocks above their 200-day), then the 10 least volatile over 252 sessions | NSE Nifty Alpha Low-Volatility 30; IIMA Indian factor data |
| residual_momentum | residuals of a 252-session regression on the Nifty 50; rank by their sum from 252 to 21 sessions ago over their standard deviation | Blitz, Huij and Martens (2011) |
| low_volatility | the 10 stocks with the lowest 252-session volatility (no trend filter on the stock) | NSE Nifty100 Low Volatility 30; Baker, Bradley and Wurgler (2011) |
| frog_in_pan | top 30 % by 12-1 return, then the 10 with the most continuous path (lowest information discreteness) | Da, Gurun and Warachka (2014) |

**Grids** (validation only): `top` 8, 10, 12 against `winners_share` 0.2, 0.3, 0.4, `lookback` 189, 252, 315 or `vol_n` 126, 189, 252.

**Gates.** Protocol v14 unchanged:
- development needs at least 100 trades for cross-sectional strategies, average net R above 0 and profit factor 1.1 or more;
- development also needs no look-ahead, no survivorship gap, costs that reconcile and realistic fills;
- validation runs every v14 check, including PBO 0.30 or less and parameter neighbours.

A strategy that passes validation gets its **single** holdout look (2025-11-01 to 2026-10-30), from a clean commit.

**Multiple testing, stated.** These are tests 35 to 38 on the same development data, and the authors of this batch had seen how the
earlier momentum strategies did. The holdout, then forward paper trading, are the defence. A holdout pass is evidence, not proof.
