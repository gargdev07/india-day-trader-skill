"""Operations: the central strategy execution registry, the session supervisor, the dashboard and the per-strategy
session report. Paper only: nothing here can reach a broker's order endpoint, approve a strategy or loosen a gate.

    python -m india_quant.ops registry [--date D]     every strategy version: where it runs, and what it did on D
    python -m india_quant.ops session [--until 15:40] the supervisor for one NSE session (starts and watches every service)
    python -m india_quant.ops dashboard [--port 8765] the local dashboard (http://127.0.0.1:8765)
    python -m india_quant.ops report [--date D]       the end-of-session report, every strategy accounted for
    python -m india_quant.ops simulate [--out DIR]    a complete simulated session, end to end, checked
"""

import os
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BASE = REPO.parent


def homes():
    """Every runtime home, in one place (each overridable for tests through its own environment variable)."""
    e = os.environ.get
    return {
        "ops": Path(e("INDIA_QUANT_OPS_HOME") or BASE / "ops"),
        "daily": Path(e("INDIA_QUANT_ENGINE_HOME") or BASE / "paper_engine"),
        "intraday": Path(e("INDIA_QUANT_INTRADAY_HOME") or BASE / "paper_intraday"),
        "intraday_shadow": Path(e("INDIA_QUANT_INTRADAY_SHADOW_HOME") or BASE / "paper_intraday_shadow"),
        "feed": Path(e("INDIA_QUANT_FEED_HOME") or BASE / "market_feed" / "kotak"),
        "news": Path(e("INDIA_QUANT_NEWS_HOME") or BASE / "news_store"),
        "data": Path(e("INDIA_QUANT_DATA_ROOT") or BASE / "qdata"),
        "history": Path(e("INDIA_QUANT_HISTORY_HOME") or BASE / "market_history" / "kotak"),
    }
