# SEBI compliance status

**Not legal advice.** This records what the system does and what would have to be checked before any real-money use.

**Today:** research and paper trading only. No order reaches a broker or an exchange, no client money is handled, and no advice is
given to anyone. The system is for its owner's own use.

**Before any live trading (none is planned or enabled), verify against SEBI's and NSE's current texts:**
- SEBI's framework for retail algorithmic trading, published in 2025 and phased in by the exchanges. It covers orders through a broker's
  API, broker-registered algorithms with exchange identifiers, an order-rate threshold above which registration is needed, and
  static-IP and API-key controls. Check which parts apply to one person running their own strategy through Zerodha's Kite Connect,
  and the current implementation dates.
- Zerodha's own terms for Kite Connect (paid plan) and any algo registration it requires.
- STT, stamp duty and the exchange fees in `config/costs/nse_statutory.json`, shared by the Zerodha and Kotak Neo
  schedules (several are graded `secondary`). Kotak Neo's brokerage by channel (API / app) and DP charge are in
  `config/costs/kotak_neo.json`, secondary until a real contract note reconciles (`python -m india_quant.research.cost_check note FILE`).
- An algo MARKET order is modelled as Kotak converts it: a LIMIT at the last price plus its protection band
  (`india_quant/protection.py`).
- Tax treatment of trading income (business income, audit thresholds).
- NSE's terms on automated downloads of its public archives (used here at a low request rate).

**Hard rule in code:** `LIVE_TRADING_ENABLED = False`, and the paper broker refuses to start beside live trading. No coding task may
change this.
