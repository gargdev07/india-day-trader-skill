import json
from datetime import datetime, timedelta

import pytest

from india_quant.broker import orders as O, recovery
from india_quant.broker.kotak import account, vault
from india_quant.broker.kotak.__main__ import main
from india_quant.broker.kotak.session import KotakNoDataError, KotakReportError, KotakSession
from india_quant.paper.ledger import Ledger


AT = datetime.fromisoformat("2026-12-10T09:20:00+05:30")
ENTRY = O.OrderRequest("entry", "ABC-EQ", "nse_cm", "BUY", 10, "LIMIT", "MIS", price=100)
STOP = O.OrderRequest("stop", "ABC-EQ", "nse_cm", "SELL", 3, "STOP", "MIS", trigger=95)
KEY = "nse_cm|ABC-EQ|MIS"
BASE = "https://e21.kotaksecurities.com"
ORDER_PATH = "/quick/user/orders"
POSITION_PATH = "/quick/user/positions"


def get_order(req, broker_id, state, fill):
    return {"nOrdNo": broker_id, "ordSt": state, "trdSym": req.symbol, "exSeg": req.segment, "prod": req.product,
            "GuiOrdId": req.tag, "qty": req.qty, "fldQty": fill, "vldt": "DAY",
            "trnsTp": "B" if req.side == "BUY" else "S", "prcTp": "SL-M" if req is STOP else "L"}


ENTRY_ROW = get_order(ENTRY, "101", "open", 3)
STOP_ROW = get_order(STOP, "102", "trigger pending", 0)
POSITION = {"exSeg": "nse_cm", "trdSym": "ABC-EQ", "prod": "MIS", "qty": "3", "flBuyQty": "3", "flSellQty": "0"}


class Response:
    def __init__(self, url, body):
        self.url = url
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def geturl(self):
        return self.url

    def read(self):
        return json.dumps(self.body).encode()


def make_session(replies):
    requests = []
    reports = iter(replies)

    def opener(req):
        requests.append(req)
        if req.get_method() == "POST" and "/login/" in req.full_url:
            return Response(req.full_url, {"data": {"sid": "test-sid", "token": "test-token", "baseUrl": BASE}})
        reply = next(reports)
        url = req.full_url
        if isinstance(reply, tuple):
            url, reply = reply
        return Response(url, reply if isinstance(reply, dict) else {"stat": "Ok", "stCode": 200, "data": reply})

    session = KotakSession(opener=opener, clock=lambda: AT.timestamp())
    session.login(access_token="test-access", mobile="9876543210", ucc="TEST", totp="000000", mpin="0000")
    return session, requests


@pytest.fixture
def ledger_path(tmp_path):
    path = tmp_path / "broker.sqlite"
    ledger = Ledger(path)
    for req, broker_id in ((ENTRY, "101"), (STOP, "102")):
        recovery.reserve(ledger, req, AT.isoformat())
        recovery.record_ack(ledger, O.Ack(O.ACCEPTED, req.tag, broker_id), AT.isoformat())
    ledger.close()
    return path


def test_cli_reads_authenticated_reports_and_covers_only_filled_quantity(ledger_path, tmp_path, monkeypatch, capsys):
    position_file = tmp_path / "positions.json"
    position_file.write_text(json.dumps({KEY: 3}))
    orders = [ENTRY_ROW, STOP_ROW]
    session, requests = make_session([orders, [POSITION], orders[::-1]])
    monkeypatch.setattr(vault, "login_items", lambda **kwargs: {})
    from india_quant.broker.kotak import session as session_module
    monkeypatch.setattr(session_module, "KotakSession", lambda: type("Login", (), {"login": lambda self: session})())
    verify = account.verify
    monkeypatch.setattr(account, "verify", lambda *args: verify(*args, clock=lambda: AT + timedelta(seconds=1)))
    before = ledger_path.read_bytes()
    assert main(["verify-account", "--ledger", str(ledger_path), "--expected-positions", str(position_file)]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["verified"] and result["open_positions"] == 1
    assert result["orders"][0]["filled_qty"] == 3
    assert ledger_path.read_bytes() == before
    reads = requests[2:]
    assert [req.full_url for req in reads] == [BASE + ORDER_PATH, BASE + POSITION_PATH, BASE + ORDER_PATH]
    assert all(req.get_method() == "GET" and req.data is None and req.get_header("Auth") == "test-token"
               for req in reads)


@pytest.mark.parametrize("stop", [
    dict(STOP_ROW, ordSt="rejected"),
    dict(STOP_ROW, ordSt="open pending"),
    dict(STOP_ROW, qty=2),
    dict(STOP_ROW, qty=10),
    dict(STOP_ROW, prod="CNC"),
    dict(STOP_ROW, vldt="IOC"),
])
def test_rejected_pending_wrong_quantity_product_or_validity_does_not_protect(stop, ledger_path):
    book = [ENTRY_ROW, stop]
    session, _ = make_session([book, [POSITION], book])
    ledger = Ledger(ledger_path, read_only=True)
    try:
        result = account.verify(session, ledger, {KEY: 3}, clock=lambda: AT + timedelta(seconds=1))
    finally:
        ledger.close()
    assert not result["stop_quantity_verified"]


def test_day_stop_outside_session_and_stop_without_exposure_are_flagged(ledger_path):
    book = [ENTRY_ROW, STOP_ROW]
    session, _ = make_session([book, [POSITION], book])
    ledger = Ledger(ledger_path, read_only=True)
    try:
        result = account.verify(session, ledger, {KEY: 3}, clock=lambda: AT.replace(hour=16))
        assert not result["stop_quantity_verified"]
        assert "session hours" in result["protection_problems"][0]["reason"]
        book = [dict(ENTRY_ROW, fldQty=0), STOP_ROW]
        session, _ = make_session([book, [], book])
        result = account.verify(session, ledger, {}, clock=lambda: AT + timedelta(seconds=1))
        assert result["reconciled"] and not result["stop_quantity_verified"]
    finally:
        ledger.close()


def test_same_side_working_exit_can_overclose_position(ledger_path):
    extra_exit = dict(STOP_ROW, nOrdNo="103", ordSt="open", prcTp="L", GuiOrdId=None)
    book = [ENTRY_ROW, STOP_ROW, extra_exit]
    session, _ = make_session([book, [POSITION], book])
    ledger = Ledger(ledger_path, read_only=True)
    try:
        result = account.verify(session, ledger, {KEY: 3}, clock=lambda: AT + timedelta(seconds=1))
        assert not result["stop_quantity_verified"]
        assert "another working exit" in result["protection_problems"][0]["reason"]
    finally:
        ledger.close()


@pytest.mark.parametrize(("first", "positions", "last", "elapsed", "error"), [
    ([ENTRY_ROW, STOP_ROW], [POSITION], [ENTRY_ROW], 1, "changed"),
    ([ENTRY_ROW, STOP_ROW], [POSITION], [ENTRY_ROW, STOP_ROW], 11, "fresh"),
    ([ENTRY_ROW, STOP_ROW], [], [ENTRY_ROW, STOP_ROW], 1, "disagree"),
    ([dict(ENTRY_ROW, fldQty=None)], [], [], 1, "invalid quantity"),
    ([ENTRY_ROW], [dict(POSITION, cfBuyQty="1")], [ENTRY_ROW], 1, "carry-forward"),
    ({"stat": "Not_Ok", "stCode": 1003, "emsg": "test-token"}, [], [], 1, "did not confirm success"),
])
def test_uncertain_evidence_fails_closed(first, positions, last, elapsed, error, ledger_path):
    session, _ = make_session([first, positions, last])
    times = iter([AT + timedelta(seconds=1), AT + timedelta(seconds=1 + elapsed)])
    ledger = Ledger(ledger_path, read_only=True)
    try:
        with pytest.raises(KotakReportError, match=error) as exc:
            account.verify(session, ledger, {KEY: 3}, clock=lambda: next(times))
    finally:
        ledger.close()
    assert "test-token" not in str(exc.value)


def test_order_report_refuses_unknown_host_and_redirect():
    session, requests = make_session([("https://example.com/", [])])
    session.base_url = "https://e21.kotaksecurities.com.example.com"
    with pytest.raises(KotakReportError, match="base URL"):
        session.account_report("orders")
    assert len(requests) == 2
    session.base_url = BASE
    with pytest.raises(KotakReportError, match="redirected"):
        session.account_report("orders")
    assert "Auth" not in requests[-1].headers
    assert "Auth" in requests[-1].unredirected_hdrs


def test_no_data_is_distinct_from_a_refused_order_report():
    no_data = {"stat": "Not_Ok", "stCode": 5203, "errMsg": "No Data", "desc": "data not found"}
    refused = dict(no_data, errMsg="unexpected broker text")
    session, _ = make_session([no_data, refused])
    with pytest.raises(KotakNoDataError, match="No Data .5203."):
        session.account_report("orders")
    assert session.is_valid()
    with pytest.raises(KotakReportError, match="broker code 5203") as failure:
        session.account_report("positions")
    assert not isinstance(failure.value, KotakNoDataError)
    assert "unexpected broker text" not in str(failure.value)


@pytest.mark.parametrize(("outstanding", "expected", "reconciled"), [
    (False, {}, True),
    (False, {KEY: 3}, False),
    (True, {}, False),
])
def test_documented_no_data_reconciles_only_when_orders_and_positions_match(
        outstanding, expected, reconciled, ledger_path, tmp_path):
    no_data = {"stat": "Not_Ok", "stCode": 5203, "errMsg": "No Data", "desc": "data not found"}
    session, _ = make_session([no_data, no_data, no_data])
    if not outstanding:
        ledger_path = tmp_path / "empty.sqlite"
        Ledger(ledger_path).close()
    ledger = Ledger(ledger_path, read_only=True)
    try:
        result = account.verify(session, ledger, expected, clock=lambda: AT + timedelta(seconds=1))
    finally:
        ledger.close()
    assert result["reconciled"] is reconciled
    assert result["open_positions"] == 0


HOLDING = {"exchangeSegment": "nse_cm", "symbol": "IDEA", "quantity": 35,
           "sellableQuantity": 30, "isAlternateScrip": False}
EXPECTED_HOLDING = {"nse_cm|IDEA": {"quantity": 35, "sellable_quantity": 30}}


def test_holdings_get_only_and_independent_expected_quantities():
    session, requests = make_session([{"data": [HOLDING]}, {"data": [dict(HOLDING, isAlternateScrip="")]}])
    result = account.verify_holdings(session, EXPECTED_HOLDING, clock=lambda: AT)
    assert result["verified"] and not result["overnight_protection_verified"]
    assert len(requests[2:]) == 2
    assert all(req.get_method() == "GET" and req.full_url == BASE + "/portfolio/v1/holdings"
               and req.data is None for req in requests[2:])


@pytest.mark.parametrize("expected", [{}, {"nse_cm|IDEA": {"quantity": 35, "sellable_quantity": 35}}])
def test_holdings_mismatch(expected):
    session, _ = make_session([{"data": [HOLDING]}] * 2)
    result = account.verify_holdings(session, expected, clock=lambda: AT)
    assert not result["verified"] and result["mismatch_count"] == 1


def test_empty_holdings_requires_success_envelope():
    session, _ = make_session([{"data": []}] * 2)
    assert account.verify_holdings(session, {}, clock=lambda: AT)["verified"]
    session, _ = make_session([{"stat": "Not_Ok", "stCode": 5203, "errMsg": "No Data", "desc": "data not found"}])
    with pytest.raises(KotakReportError):
        account.verify_holdings(session, {}, clock=lambda: AT)


@pytest.mark.parametrize("rows", [[dict(HOLDING, isAlternateScrip=True)], [HOLDING, HOLDING],
                                   [dict(HOLDING, sellableQuantity=36)], [dict(HOLDING, quantity=True)],
                                   [dict(HOLDING, exchangeSegment="nse_fo")], [dict(HOLDING, isAlternateScrip=None)]])
def test_ambiguous_or_invalid_holdings_rejected(rows):
    session, _ = make_session([{"data": rows}])
    with pytest.raises(KotakReportError):
        account.verify_holdings(session, EXPECTED_HOLDING, clock=lambda: AT)


def test_holdings_change_between_reads_fails():
    session, _ = make_session([{"data": [HOLDING]}, {"data": [dict(HOLDING, sellableQuantity=29)]}])
    with pytest.raises(KotakReportError):
        account.verify_holdings(session, EXPECTED_HOLDING, clock=lambda: AT)


def test_holdings_cli(tmp_path, monkeypatch, capsys):
    path = tmp_path / "holdings.json"
    path.write_text(json.dumps(EXPECTED_HOLDING))
    session, _ = make_session([{"data": [HOLDING]}] * 2)
    monkeypatch.setattr(vault, "login_items", lambda **kwargs: {})
    from india_quant.broker.kotak import session as session_module
    monkeypatch.setattr(session_module, "KotakSession", lambda: type("Login", (), {"login": lambda self: session})())
    assert main(["verify-holdings", "--expected-holdings", str(path)]) == 0
    assert json.loads(capsys.readouterr().out)["verified"]


LIMITS = {"Net": "10157.08", "NotionalCash": "0", "CollateralValue": "10197.48", "MarginUsed": "40.40"}
LIMIT_REPLY = dict(LIMITS, stat="Ok", stCode=200, EntityId="private-test-account")


def test_limits_reconcile_fixed_read_only_post_and_hide_identifiers():
    from urllib.parse import parse_qs
    session, requests = make_session([LIMIT_REPLY, LIMIT_REPLY])
    reply = account.verify_limits(session, LIMITS, clock=lambda: AT)
    assert reply["verified"] and not reply["entry_authorized"] and not reply["cash_only_buying_power_verified"]
    assert "private-test-account" not in json.dumps(reply)
    assert len(requests[2:]) == 2
    for req in requests[2:]:
        assert req.full_url == BASE + "/quick/user/limits" and req.get_method() == "POST"
        assert json.loads(parse_qs(req.data.decode())["jData"][0]) == {"seg": "ALL", "exch": "ALL", "prod": "ALL"}


@pytest.mark.parametrize("value", [None, True, 1.0, "NaN", "Infinity", "1e3", "0.001", " 10"])
def test_limits_reject_non_exact_amounts(value):
    session, _ = make_session([dict(LIMIT_REPLY, Net=value)])
    with pytest.raises(KotakReportError):
        account.verify_limits(session, LIMITS, clock=lambda: AT)


def test_limits_changed_or_unmatched():
    session, _ = make_session([LIMIT_REPLY, dict(LIMIT_REPLY, Net="20")])
    with pytest.raises(KotakReportError):
        account.verify_limits(session, LIMITS, clock=lambda: AT)
    session, _ = make_session([LIMIT_REPLY, LIMIT_REPLY])
    reply = account.verify_limits(session, dict(LIMITS, NotionalCash="20"), clock=lambda: AT)
    assert not reply["verified"] and reply["mismatch_fields"] == ["NotionalCash"]


@pytest.mark.parametrize("reply", [{"stat": "Not_Ok", "stCode": 5203, "errMsg": "No Data"},
                                   dict(LIMIT_REPLY, stat="Not_Ok", stCode=1003),
                                   dict(LIMIT_REPLY, error="bad"),
                                   ("https://untrusted.invalid", LIMIT_REPLY)])
def test_limits_reject_error_or_redirect(reply):
    session, _ = make_session([reply])
    with pytest.raises(KotakReportError):
        account.verify_limits(session, LIMITS, clock=lambda: AT)


def test_limits_cli(tmp_path, monkeypatch, capsys):
    path = tmp_path / "limits.json"
    path.write_text(json.dumps(LIMITS))
    session, _ = make_session([LIMIT_REPLY, LIMIT_REPLY])
    monkeypatch.setattr(vault, "login_items", lambda **kwargs: {})
    from india_quant.broker.kotak import session as session_module
    monkeypatch.setattr(session_module, "KotakSession", lambda: type("Login", (), {"login": lambda self: session})())
    assert main(["verify-limits", "--expected-limits", str(path)]) == 0
    assert json.loads(capsys.readouterr().out)["verified"]
