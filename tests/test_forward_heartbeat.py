import datetime as dt
from types import SimpleNamespace

from india_quant.engine.sessions import ForwardRuntime
from india_quant.engine.service import Service


def test_forward_batch_callback_stops_at_session_boundary():
    runtime = object.__new__(ForwardRuntime)
    runtime.e = SimpleNamespace(cfg={'forward': {}}, state=SimpleNamespace(session_failures={}))
    days = [dt.date(2026, 12, 1), dt.date(2026, 12, 2)]
    runtime.pending = lambda through: (days, [])
    runtime.run_session = lambda day: {'session': str(day), 'skipped': False}
    events = []
    reports, _ = runtime.run_pending(on_report=lambda report: events.append(report) or False)
    assert events == reports == [{'session': '2026-12-01', 'skipped': False}]


def test_forward_service_heartbeats_during_idle_poll(monkeypatch):
    from india_quant.engine import service, sessions
    svc = object.__new__(Service)
    svc.cfg = {'forward': {'poll_seconds': 10}, 'service': {'heartbeat_seconds': 2}}
    svc.engine = object()
    svc.stop_requested = None
    svc.last_event = None
    svc._signals = svc._open = svc.write_monitor = lambda: None
    svc._close = lambda reason: None
    clock = [0.0]
    beats = []
    svc.heartbeat = lambda: beats.append((clock[0], svc.last_event))
    def controls():
        if clock[0] >= 5:
            svc.stop_requested = 'test stop'
    svc._controls = controls
    def report(through, on_report):
        record = {'session': '2026-12-01', 'skipped': False}
        on_report(record)
        return [record], []
    monkeypatch.setattr(sessions, 'ForwardRuntime', lambda *args: SimpleNamespace(run_pending=report))
    monkeypatch.setattr(service.time, 'monotonic', lambda: clock[0])
    monkeypatch.setattr(service.time, 'sleep', lambda seconds: clock.__setitem__(0, clock[0] + seconds))
    reason, reports = svc.run_forward('unused')
    assert reason == 'test stop'
    assert len(reports) == 1
    assert any(t >= 2 for t, _ in beats)
    assert all(event['session'] == '2026-12-01' for _, event in beats)
