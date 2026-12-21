# SEBI compliance status

**Not legal advice.** This records what the system does and what would have to be checked before any real-money use.

**Today:** research and paper trading only. No order reaches a broker or an exchange, no client money is handled, and no advice is
given to anyone. The system is for its owner's own use.

**Release checks reviewed on 8 December 2026**

- SEBI's retail-algo framework and exchange implementation standards apply to stock brokers from 1 April 2026. The chosen broker must confirm account onboarding, API permissions, order tagging and any exchange registration required for the strategy. [SEBI implementation circular](https://www.sebi.gov.in/legal/circulars/sep-2025/extension-of-timeline-for-implementation-of-sebi-circular-dated-february-04-2025-on-safer-participation-of-retail-investors-in-algorithmic-trading-_96979.html) · [NSE implementation standards](https://nsearchives.nseindia.com/content/circulars/INVG67858.pdf)
- Kotak Neo requires order requests and session creation from the whitelisted static IP. Zerodha requires a static IP for API order placement as well. The project has no verified ordering route or account-level reconciliation evidence. [Kotak Neo static IP requirements](https://www.kotakneo.com/platform/kotak-neo-trade-api/static-ip-details/) · [Zerodha static IP requirements](https://support.zerodha.com/category/trading-and-markets/general-kite/kite-api/articles/static-ip)
- STT, stamp duty and the exchange fees in `config/costs/nse_statutory.json`, shared by the Zerodha and Kotak Neo
  schedules (several are graded `secondary`). Kotak Neo's brokerage by channel (API / app) and DP charge are in
  `config/costs/kotak_neo.json`, secondary until a real contract note reconciles (`python -m india_quant.research.cost_check note FILE`).
- An algo MARKET order is modelled as Kotak converts it: a LIMIT at the last price plus its protection band
  (`india_quant/protection.py`).
- Tax treatment of trading income (business income, audit thresholds).
- NSE's terms on automated downloads of its public archives (used here at a low request rate).

**Hard rule in code:** `LIVE_TRADING_ENABLED = False`, and the paper broker refuses to start beside live trading. No coding task may
change this.
