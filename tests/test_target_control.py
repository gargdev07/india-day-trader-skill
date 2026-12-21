import datetime as dt
import pytest
from india_quant.live import target_control as C, target_daily as D
from india_quant import calendar as cal


def test_persistent_pause_blocks_buy_gate_without_calling_delegate(tmp_path):
    assert not C.status(tmp_path)["paused"]
    C.set_pause(tmp_path,True,"testing")
    assert C.status(tmp_path)["paused"]
    def refused(*a): raise AssertionError("delegate must not be called")
    ok,reasons,evidence=C.entry_gate(tmp_path,refused,"ABC","test",dt.datetime.now(cal.ist()))
    assert not ok and "monthly_manual_entry_pause" in reasons and evidence["manual_entry_control"]["paused"]
    C.set_pause(tmp_path,False,"reviewed")
    assert C.entry_gate(tmp_path,lambda *_:(True,[],{}),"ABC","test",None)==(True,[],{})


def test_broken_marker_fails_closed_and_empty_reason_rejected(tmp_path):
    with pytest.raises(ValueError):
        C.set_pause(tmp_path,True," ")
    p=C.path(tmp_path);p.parent.mkdir(parents=True);p.write_text("{",encoding="utf-8")
    assert C.status(tmp_path)["paused"]


def test_paused_accounted_session_not_replayed():
    day=dt.date(2026,12,18)
    assert not D.plan({"captures":["2026-12-17"],"manually_paused_sessions":[str(day)],"accounted_sessions":[]},day,False,True)[0]
