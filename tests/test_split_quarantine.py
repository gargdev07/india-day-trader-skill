import datetime as dt
from unittest.mock import patch

import pytest

from india_quant.data import pipeline, yahoo


def test_offline_unrequested_is_strict_by_default(tmp_path):
    err = yahoo.YahooUnresolved("ABC", "not_requested", "missing")
    with patch.object(yahoo, "answer", side_effect=err):
        with pytest.raises(pipeline.SplitSourceUnresolved):
            pipeline.resolve_splits(None, None, {"ABC": dt.date(2026, 1, 2)},
                                    dt.date(2026, 1, 1), dt.date(2026, 1, 3), {}, tmp_path)


def test_explicit_offline_quarantine_preserves_verified_answers(tmp_path):
    def answer(store, fetcher, symbol, *args, **kwargs):
        if symbol == "ABC":
            raise yahoo.YahooUnresolved(symbol, "not_requested", "missing")
        return {"splits": [], "from": "cache"}

    quarantine = []
    with patch.object(yahoo, "answer", side_effect=answer):
        result = pipeline.resolve_splits(None, None, {"ABC": dt.date(2026, 1, 2), "XYZ": dt.date(2026, 1, 2)},
                                         dt.date(2026, 1, 1), dt.date(2026, 1, 3), {}, tmp_path,
                                         quarantine=quarantine)
    assert result == {"XYZ": []}
    assert quarantine == ["ABC"]


def test_quarantine_does_not_hide_source_errors(tmp_path):
    err = yahoo.YahooUnresolved("ABC", "rate_limited", "HTTP 429", 429)
    with patch.object(yahoo, "answer", side_effect=err):
        with pytest.raises(pipeline.SplitSourceUnresolved):
            pipeline.resolve_splits(None, None, {"ABC": dt.date(2026, 1, 2)},
                                    dt.date(2026, 1, 1), dt.date(2026, 1, 3), {}, tmp_path, quarantine=[])
