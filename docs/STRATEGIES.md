# Strategies (Phase 2)

`india_quant/strategy/`: one interface, one engine, one registry for every strategy.

```
python -m india_quant.strategy list            # every strategy with kind, timeframe, status
python -m india_quant.strategy show momentum_12_1
python -m india_quant.strategy check           # definitions vs research/strategy_lock.json
python -m india_quant.strategy history oversold
```

## The interface

| piece | what |
| --- | --- |
| `Definition` (frozen) | id, version, hypothesis, source, kind (per_stock / cross_sectional / intraday), timeframe, universe, required data, parameters, written entry / exit / stop / time rules, sizing, risks, data status |
| fingerprint | sha256 over the rule-defining fields (id, version, kind, timeframe, params, entry, exit, stop, direction, time rules). Notes and risks are free to edit; a rule change needs a new version |
| `Signal` | strategy id and version, instrument, bar, direction, reference price, stop distance, target R, reason, feature values, market regime, expiry, quantity proposal (set by sizing, never by the strategy) |
| `ExitPlan` | stop distance, target R, max bars, exit rule at a close, hard exit (rebalance) |
| `features` | causal series: SMA, EMA, RSI, ATR, highest / lowest, MACD, Bollinger, ADX, Supertrend, Donchian, relative volume, gap %, realised volatility, session VWAP, trailing return, NR7. Every one is tested for look-ahead by recomputing on truncated data |
| `sim` | one execution model: next-open (daily) or signal-close (intraday) entries, gaps through the stop fill at the open, stop beats target in the same bar, NSE tick grid, dated costs (a same-day exit is charged as intraday), whole-share sizing |
| `registry` | the lock file and the append-only lifecycle history (`research/strategy_status.json`): RESEARCH, BACKTESTED, VALIDATION, PAPER_APPROVED, PAPER_ACTIVE, SUSPENDED, REJECTED. Transitions are checked; promotions need evidence; a rejected strategy returns only as a new version |

## The library (25 strategies)

| id | kind | status | notes |
| --- | --- | --- | --- |
| breakout_20d, bull_flag, reclaim_ma20, oversold, oversold_bounce | daily per stock | REJECTED | trader-scanner setups, 5-day swing |
| rsi2_trend, high52_trend | daily per stock | REJECTED | pre-registered 2026-11-01 |
| momentum_12_1 | cross-sectional | REJECTED | pre-registered; forward-tracked from 2026-11-02 by `python -m india_quant.live daily` (evidence only) |
| orb_15m | intraday | REJECTED | trader-entry / trader-exit rules |
| trend_pullback | daily per stock | RESEARCH | new |
| rvol_breakout | daily per stock | RESEARCH | new |
| volatility_expansion | daily per stock | RESEARCH | new (NR7) |
| rs_momentum | cross-sectional | RESEARCH | new, vs the Nifty 50 |
| sector_momentum | cross-sectional | RESEARCH | new; only today's industry labels exist (a classification look-ahead every report must state) |
| vwap_reclaim | intraday | RESEARCH | new; needs 5-minute bars with volume (Yahoo keeps ~60 sessions) |
| intraday_mean_reversion | intraday | RESEARCH | new; same data limit |
| gap_and_go | intraday | RESEARCH | new; same data limit |

Statuses in this table are as of Phase 2. Current statuses are in
`research/LEADERBOARD.md`: Phases 3 and 4 rejected every testable strategy
(`research/PHASE3_RESULTS.md`, `research/PHASE4_RESULTS.md`). The four index-futures
strategies (fut_tsmom, fut_donchian, fut_rsi2, fut_turn_of_month) are described in
`docs/FUTURES.md`, and the four index-options strategies in `docs/OPTIONS.md`
(`research/PHASE5_RESULTS.md`). Nine more, covering futures basis and momentum,
directional options, debit spreads and expiry-day trades, are described in the same two
files and were rejected too (`research/GAP_RESEARCH_RESULTS.md`).

Each new strategy has a written hypothesis and source, exact rules and unit
tests that build scenarios where it must fire and where it must not.

## Parity: the ports are exact

`research/parity_phase2.py` runs every ported strategy through both the old
backtester and the new engine on the same cached data (Nifty 50 + Next 50, as
of 2026-11-01). Result (2026-11-02): **PARITY OK**.

| strategy | trades old / new | gross R differences | net R differences |
| --- | --- | --- | --- |
| breakout_20d | 5,802 / 5,802 | 0 | 311, all same-day exits |
| bull_flag | 1,541 / 1,542 | 0 | 47, all same-day |
| reclaim_ma20 | 5,106 / 5,108 | 0 | 199, all same-day |
| oversold | 1,323 / 1,324 | 0 | 52, all same-day |
| oversold_bounce | 1,211 / 1,213 | 0 | 43, all same-day |
| rsi2_trend | 2,439 / 2,439 | 0 | 14, all same-day |
| high52_trend | 935 / 935 | 0 | 16, all same-day |
| momentum_12_1 | 302 / 302 | 0 | 7, all same-day |
| orb_15m | 3,251 / 3,251 | 0 | 0 |

Two deliberate corrections, both now in the engine:
1. A position bought and sold on the same day is charged intraday costs (in
   India a same-day buy and sell is intraday for STT whatever the product);
   the old daily backtester charged delivery.
2. A trade that finished before the data ends is counted; the old engine
   dropped any signal within 5 sessions of the end even if it had stopped out.
   That adds the 6 trades above, all in the last days of the data.

## Discipline

- The 8 new strategies are **not backtested in Phase 2.** Phase 3 first
  freezes a final holdout period; looking at results before that would spend
  the holdout before it exists.
- An AI-suggested idea becomes testable only as a new Definition in this
  library, committed, with a fingerprint in the lock file.
