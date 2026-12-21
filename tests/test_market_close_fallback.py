from datetime import date
from unittest.mock import patch
from pathlib import Path
from india_quant.ops import api


def test_last_close_not_as_live_tick(tmp_path):
    h = {k: tmp_path / k for k in ("intraday", "intraday_shadow", "data")}
    with patch.object(api, "_previous_closes", return_value={"NIFTY 50": 23000.0, "__index_date__": "2026-12-17", "__date__": "2026-12-18"}):
        result = api.markets(date(2026, 12, 21), h)
    assert not result["available"]
    assert result["has_prices"]
    row = next(x for x in result["instruments"] if x["symbol"] == "NIFTY 50")
    assert row["last"] == 23000.0
    assert row["price_source"] == row["status"] == "previous_close"
    assert row["price_date"] == "2026-12-17"
    assert row["change"] is None and row["change_pct"] is None
