import json
import sqlite3

import pytest

from india_quant.broker import orders as O, recovery
from india_quant.paper.ledger import Ledger


AT = "2026-12-10T09:20:00+05:30"
LATER = "2026-12-10T09:20:10+05:30"
REQUEST = O.OrderRequest("test-entry", "ABC-EQ", "nse_cm", "BUY", 10, "LIMIT", "MIS", price=100)


def order(**updates):
    fields = {"broker_order_id": "101", "tag": REQUEST.tag, "status": O.PARTIALLY_FILLED,
              "symbol": REQUEST.symbol, "side": REQUEST.side, "qty": 10, "filled_qty": 3}
    return O.BrokerOrderEvent(**dict(fields, **updates))


def test_crash_after_reservation_blocks_resend_and_reconciles_partial_fill(tmp_path):
    path = tmp_path / "broker.sqlite"
    writer = Ledger(path)
    recovery.reserve(writer, REQUEST, AT)
    writer.close()
    writer = Ledger(path)
    try:
        with pytest.raises(ValueError, match="already reserved"):
            recovery.reserve(writer, REQUEST, LATER)
        assert not recovery.reconcile(writer, LATER, [], {}, {})["reconciled"]
        assert not recovery.reconcile(writer, AT, [order()], {}, {})["reconciled"]
        expected = {REQUEST.symbol: 3}
        result = recovery.reconcile(writer, LATER, [order(), order(status=O.WORKING, filled_qty=0)], expected, expected)
        assert result["reconciled"] and result["orders"][0]["filled_qty"] == 3
    finally:
        writer.close()


def test_stale_second_writer_cannot_get_a_reservation(tmp_path):
    path = tmp_path / "broker.sqlite"
    first, second = Ledger(path), Ledger(path)
    try:
        recovery.reserve(first, REQUEST, AT)
        with pytest.raises(ValueError, match="already reserved"):
            recovery.reserve(second, REQUEST, AT)
        unrelated = O.OrderRequest("other", "XYZ-EQ", "nse_cm", "BUY", 1, "LIMIT", "MIS", price=100)
        with pytest.raises(sqlite3.IntegrityError):
            recovery.reserve(second, unrelated, AT)
    finally:
        first.close()
        second.close()


def test_conflicting_identity_missing_positions_and_ack_id_mismatch_block(tmp_path):
    writer = Ledger(tmp_path / "broker.sqlite")
    try:
        recovery.reserve(writer, REQUEST, AT)
        recovery.record_ack(writer, O.Ack(O.ACCEPTED, REQUEST.tag, "101"), AT)
        expected = {REQUEST.symbol: 3}
        for book in ([order(symbol="XYZ-EQ")], [order(), order(broker_order_id="102")],
                     [order(broker_order_id="201")], [order(status=O.UNKNOWN)],
                     [order(), order(tag=None, broker_order_id="102", status=O.FILLED, filled_qty=10)]):
            assert not recovery.reconcile(writer, LATER, book, expected, expected)["reconciled"]
        assert not recovery.reconcile(writer, LATER, [order()], expected, None)["reconciled"]
        assert not recovery.reconcile(writer, LATER, [order()], expected, {})["reconciled"]
    finally:
        writer.close()


def test_command_reports_a_read_only_reconciliation(tmp_path, capsys):
    path = tmp_path / "broker.sqlite"
    writer = Ledger(path)
    recovery.reserve(writer, REQUEST, AT)
    recovery.record_ack(writer, O.Ack(O.UNKNOWN, REQUEST.tag), AT)
    writer.close()
    snapshot = tmp_path / "snapshot.json"
    snapshot.write_text(json.dumps({"observed_at": LATER, "orders": [O.as_dict(order())],
                                    "expected_positions": {REQUEST.symbol: 3},
                                    "broker_positions": {REQUEST.symbol: 3}}), encoding="utf-8")
    before = path.read_bytes()
    assert recovery.main(["--ledger", str(path), "--snapshot", str(snapshot)]) == 0
    assert json.loads(capsys.readouterr().out)["reconciled"]
    assert path.read_bytes() == before
