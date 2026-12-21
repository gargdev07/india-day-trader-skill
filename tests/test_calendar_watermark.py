import datetime as dt
import socket
import urllib.error

import pytest

from india_quant.data import nse
from india_quant.data.pipeline import ingest, settled_through
from india_quant.data.store import RawStore
from india_quant.data.store import STATUS_NOT_PUBLISHED, STATUS_OK


class Store:
    def __init__(self, status):
        self.status = status

    def meta(self, provider, segment, key):
        return {"status": self.status} if self.status is not None else None


def test_unknown_calendar_does_not_settle_a_missing_session():
    day = dt.date(2027, 1, 4)
    last, problems = settled_through(Store(STATUS_NOT_PUBLISHED), day, day, scheduled=lambda _: None)
    assert last is None
    assert problems == [{"date": str(day), "segments": {"cm": STATUS_NOT_PUBLISHED, "fo": STATUS_NOT_PUBLISHED}}]


def test_verified_closure_and_published_sessions_still_settle():
    day = dt.date(2026, 12, 25)
    assert settled_through(Store(None), day, day, scheduled=lambda _: False) == (None, [])
    assert settled_through(Store(STATUS_OK), day, day, scheduled=lambda _: None) == (day, [])


def test_no_calendar_only_accepts_explicit_not_published():
    day = dt.date(2026, 12, 25)
    assert settled_through(Store(STATUS_NOT_PUBLISHED), day, day) == (None, [])
    assert settled_through(Store("failed"), day, day)[1]


def test_dns_failure_stops_ingestion_without_retrying_each_date(tmp_path):
    calls, sleeps = [], []

    def unavailable(request):
        calls.append(request.full_url)
        raise urllib.error.URLError(socket.gaierror(-2, "name resolution failed"))

    fetcher = nse.Fetcher(opener=unavailable, sleep=sleeps.append, pause=0)
    start = dt.date(2026, 12, 11)
    count, failed = ingest(RawStore(tmp_path), fetcher, start, start + dt.timedelta(days=6),
                           today=start + dt.timedelta(days=7), log=lambda _: None)
    assert count == 0 and len(failed) == 1
    assert len(calls) == 1 and not sleeps
    with pytest.raises(nse.NSEHostUnavailable):
        fetcher.get(nse.BASE)
    assert len(calls) == 1


def test_daily_does_not_process_after_fetch_failure(tmp_path, monkeypatch):
    from india_quant.live import daily
    from india_quant.data import pipeline

    monkeypatch.setattr(pipeline, "ingest", lambda *a, **kw: (0, {"cm/2026-12-11": "DNS failure"}))

    def unexpected(*args, **kwargs):
        pytest.fail("processing or reference fetch ran after a failed fetch")

    monkeypatch.setattr(pipeline, "process_cash", unexpected)
    monkeypatch.setattr(pipeline, "fetch_symbol_changes", unexpected)
    with pytest.raises(nse.NSEDataError, match="processing skipped"):
        daily.step_nse(tmp_path, dt.date(2026, 12, 17), [])
