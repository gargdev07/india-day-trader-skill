import datetime as dt
import json
import sqlite3
from dataclasses import replace

import pytest

from india_quant import calendar as cal
from india_quant.broker import orders
from india_quant.live import readiness
from india_quant.live.target_book import OPEN, OPEN_DONE, TARGET
from india_quant.live.target_shadow import SETUP, SOURCE, WINDOW, journal_manifest
from india_quant.paper.ledger import Ledger
from india_quant.strategy import registry, sim


def test_ledger_evidence_needs_prior_capture_and_real_session_source(tmp_path):
    strategy = registry.get("mom2_plain")
    key = strategy.definition.key()
    when = dt.datetime(2026, 11, 2, 16, tzinfo=cal.ist())
    next_day = when + dt.timedelta(days=1)
    path = tmp_path / "shadow.sqlite"
    ledger = Ledger(path)
    ledger.append(when.isoformat(), SETUP, {"strategy": key})
    ledger.append(when.isoformat(), TARGET, {"key": key, "date": "2026-11-02",
                                           "fingerprint": strategy.definition.fingerprint()})
    ledger.append(next_day.isoformat(), "eod_snapshot", {"date": "2026-11-03", "equity": 100000})
    ledger.close()
    assert readiness.shadow_evidence(path, strategy)["observed_sessions"] == []
    ledger = Ledger(path, read_only=True)
    try:
        with pytest.raises(sqlite3.OperationalError):
            ledger.append(when.isoformat(), SOURCE, {})
    finally:
        ledger.close()
    ledger = Ledger(path)
    try:
        ledger.append(next_day.isoformat(), SOURCE, {"target": "2026-11-03", "date": "2026-11-03",
                                                     "files": ["quote-journal.jsonl"]})
    finally:
        ledger.close()
    with pytest.raises(ValueError, match="no prior capture"):
        readiness.shadow_evidence(path, strategy)


def test_same_tag_on_distinct_broker_orders_is_ambiguous():
    req = orders.OrderRequest("id", "AAA-EQ", "nse_cm", "BUY", 10, "LIMIT", "CNC", price=10)
    book = [orders.BrokerOrderEvent(str(i), orders.WORKING, 0, tag=req.tag) for i in (1, 2)]
    assert orders.lookup_unknown(req, book, tag_verified=True) == (orders.AMBIGUOUS, book)
    assert orders.resolve_unknown(req.tag, book) is None


@pytest.mark.parametrize("missing,window,observed", [([], True, ["2026-11-03"]), (["AAA"], True, []), ([], False, [])])
def test_shadow_counts_only_sessions_with_complete_quote_coverage(tmp_path, missing, window, observed):
    strategy = registry.get("mom2_plain")
    key = strategy.definition.key()
    capture = dt.datetime(2026, 11, 2, 16, tzinfo=cal.ist())
    session = cal.session(dt.date(2026, 11, 3))
    opening = session.open + dt.timedelta(minutes=1)
    day = session.date.isoformat()
    path = tmp_path / "shadow.sqlite"
    ledger = Ledger(path)
    ledger.append(capture.isoformat(), SETUP, {"strategy": key})
    ledger.append(capture.isoformat(), TARGET, {"key": key, "date": "2026-11-02",
                                               "fingerprint": strategy.definition.fingerprint()})
    ledger.append(opening.isoformat(), SOURCE, {"target": "2026-11-02", "date": day,
                                                "files": [{"file": "quotes.jsonl", "sha256": "a" * 64}],
                                                "required_opening_quotes": ["AAA"], "missing_opening_quotes": missing})
    ledger.append(opening.isoformat(), OPEN, {"strategy": key, "date": day})
    ledger.append(opening.isoformat(), OPEN_DONE, {"strategy": key, "date": day})
    if window:
        ledger.append((opening+dt.timedelta(minutes=1)).isoformat(), WINDOW,
                      {'date': day, 'required_orders': [], 'missing_orders': []})
    ledger.append(cal.cash_final_close(session).isoformat(), "eod_snapshot", {"date": day, "equity": 100000})
    ledger.close()
    assert readiness.shadow_evidence(path, strategy)["observed_sessions"] == observed


def test_shadow_reports_missing_intervening_session(tmp_path):
    strategy = registry.get('mom2_plain')
    key = strategy.definition.key()
    capture = dt.datetime(2026,12,1,16,tzinfo=cal.ist())
    session = cal.session(dt.date(2026,12,3))
    opening = session.open + dt.timedelta(minutes=1)
    day = str(session.date)
    path = tmp_path/'shadow.sqlite'
    ledger = Ledger(path)
    ledger.append(capture.isoformat(), SETUP, {'strategy': key})
    ledger.append(capture.isoformat(), TARGET, {'key':key,'date':'2026-12-01','fingerprint':strategy.definition.fingerprint()})
    ledger.append(opening.isoformat(), SOURCE, {'target':'2026-12-01','date':day,'files':[{'file':'q.jsonl','sha256':'a'*64}],
                                                'required_opening_quotes':[],'missing_opening_quotes':[]})
    for kind in (OPEN, OPEN_DONE):
        ledger.append(opening.isoformat(),kind,{'strategy':key,'date':day})
    ledger.append(cal.cash_final_close(session).isoformat(),'eod_snapshot',{'date':day,'equity':100000})
    ledger.close()
    evidence = readiness.shadow_evidence(path,strategy)
    assert evidence['accounted_sessions'] == [day]
    assert evidence['missing_sessions'] == ['2026-12-02']


def test_source_audit_checks_both_retained_journal_bytes(tmp_path):
    day='2026-12-02';name='frames-001.jsonl'
    n=tmp_path/'norm'/day;r=tmp_path/'raw'/day
    n.mkdir(parents=True);r.mkdir(parents=True)
    (n/name).write_text('normalized\n');(r/name).write_text('raw\n')
    (r/name).with_suffix('.meta.json').write_text('{}')
    manifest=journal_manifest(day,[n/name],tmp_path/'raw')
    readiness.verify_source_files(day,manifest,tmp_path/'norm',tmp_path/'raw')
    (r/name).write_text('changed\n')
    with pytest.raises(ValueError,match='digest mismatch'):
        readiness.verify_source_files(day,manifest,tmp_path/'norm',tmp_path/'raw')
    (r/name).write_text('raw\n');(n/name).write_text('changed\n')
    with pytest.raises(ValueError,match='digest mismatch'):
        readiness.verify_source_files(day,manifest,tmp_path/'norm',tmp_path/'raw')
    (n/name).write_text('normalized\n');(r/'frames-extra.jsonl').write_text('raw\n')
    with pytest.raises(ValueError,match='missing or changed'):
        readiness.verify_source_files(day,manifest,tmp_path/'norm',tmp_path/'raw')


def test_legacy_quote_hash_alone_cannot_qualify_release(tmp_path):
    day='2026-12-02';name='frames-001.jsonl'
    n=tmp_path/'norm'/day;r=tmp_path/'raw'/day
    n.mkdir(parents=True);r.mkdir(parents=True)
    (n/name).write_text('normalized\n');(r/name).write_text('raw\n')
    manifest=journal_manifest(day,[n/name])
    with pytest.raises(ValueError,match='no raw digest'):
        readiness.verify_source_files(day,manifest,tmp_path/'norm',tmp_path/'raw')


def test_capture_sector_provenance_requires_current_matching_labels():
    captured=dt.datetime(2026,12,1,17,tzinfo=cal.ist())
    source={'key':'ind_nifty500list_2026-12-01.csv','sha256':'x','retrieved_at':captured.isoformat()}
    class History:
        def as_of(self, now):return {'ABC':'Finance'},source
    payload={'sector_source':source,'targets':[{'symbol':'ABC'}],'sectors':{'ABC':'Finance'}}
    readiness.verify_capture_sectors(payload,captured,History())
    with pytest.raises(ValueError,match='unverified sector labels'):
        readiness.verify_capture_sectors(dict(payload,sectors={'ABC':'UNKNOWN'}),captured,History())
    source['key']='ind_nifty500list_2026-11-30.csv'
    with pytest.raises(ValueError,match='not from the capture session'):
        readiness.verify_capture_sectors(payload,captured,History())


def test_late_working_status_does_not_reopen_cancelled_order():
    known = {"id": orders.BrokerOrderEvent("id", orders.CANCELLED, 2, qty=10)}
    inc, state = orders.apply_update(known, orders.BrokerOrderEvent("id", orders.WORKING, 2, qty=10))
    assert inc == 0 and state.status == orders.CANCELLED
    inc, state = orders.apply_update(known, orders.BrokerOrderEvent("id", orders.PARTIALLY_FILLED, 4, qty=10))
    assert inc == 2 and state.status == orders.CANCELLED


def test_approval_is_bound_to_strategy_version_and_fingerprint(tmp_path):
    definition = registry.get("trend_pullback").definition
    path = tmp_path / "status.json"
    approval = {"version": definition.version, "status": "PAPER_ACTIVE", "fingerprint": definition.fingerprint()}
    path.write_text(json.dumps({definition.id: [approval]}), encoding="utf-8")
    assert registry.status_for(definition, path) == "PAPER_ACTIVE"
    assert registry.status_for(replace(definition, version="999"), path) is None
    assert registry.status_for(replace(definition, entry="different strategy rule"), path) is None


def test_only_linked_current_holdout_is_usable():
    strategy = registry.get("mom2_plain")
    baseline = {"strategy": strategy.definition.key(), "fingerprint": strategy.definition.fingerprint(),
                "engine_version": sim.ENGINE_VERSION, "protocol_sha256": "sha", "verdict": "PASS"}
    rows = [dict(baseline, id="1", kind="validation"),
            dict(baseline, id="2", kind="holdout_opened", validation_id="1"),
            dict(baseline, id="3", kind="holdout")]
    assert readiness.check_holdout(strategy, rows, "sha") == "3"
    assert readiness.check_holdout(strategy, rows, "changed") is None
    assert readiness.check_holdout(strategy, rows[1:], "sha") is None
    # Downstream validation failure invalidates an older holdout pass.
    assert readiness.check_holdout(strategy, rows+[dict(baseline,id="4",kind="revision_validation",verdict="FAIL")],"sha") is None
    assert readiness.check_holdout(strategy, rows+[dict(baseline,id="4",kind="revision_development",verdict="FAIL")],"sha") is None
    # The opening event must have linked to the latest pre-opening validation.
    stale=[dict(baseline,id="1",kind="validation"),dict(baseline,id="2",kind="revision_validation",verdict="FAIL"),
           dict(baseline,id="3",kind="holdout_opened",validation_id="1"),dict(baseline,id="4",kind="holdout")]
    assert readiness.check_holdout(strategy,stale,"sha") is None




def test_cash_archive_proof_rejects_changed_and_missing_file(tmp_path):
    import pyarrow as pa
    import pyarrow.parquet as pq
    from india_quant.live.target_shadow import cash_archive_digest
    folder=tmp_path/'validated'/'cm';folder.mkdir(parents=True)
    row={'symbol':'AAA','series':'EQ','isin':'INE000A01001','open':100.,'close':101.,'volume':1000,'valid':True}
    for day in ('2026-12-04','2026-12-07'):
        pq.write_table(pa.Table.from_pylist([row]), folder/(day+'.parquet'))
    day=dt.date(2026,12,7)
    sources={d:cash_archive_digest(tmp_path,d) for d in ('2026-12-04','2026-12-07')}
    assert readiness.verify_cash_sources(tmp_path,day,sources)['AAA']['close']==101.
    with pytest.raises(ValueError,match='proof'):
        readiness.verify_cash_sources(tmp_path,day,{})
    pq.write_table(pa.Table.from_pylist([dict(row,close=999.)]),folder/'2026-12-07.parquet')
    with pytest.raises(ValueError,match='digest mismatch'):
        readiness.verify_cash_sources(tmp_path,day,sources)


def test_closing_valuation_reconciles_exact_cash_positions_and_costs():
    from india_quant.paper.broker import State
    from india_quant.paper.models import Instrument
    state=State();state.capital=100000.;state.cash=98990.;state.total_costs=10.
    state.positions={'AAA':{'qty':10,'instrument':Instrument('AAA','cash'),'product':'CNC'}}
    day='2026-12-07';rows={'AAA':{'close':101.}}
    payload={'date':day,'equity':100000.,'cash':98990.,'positions':1,'marks':{'AAA':101.},'total_costs':10.,'realized_net_today':0.}
    assert readiness.verify_closing_valuation(state,payload,rows)==100000.
    for changes in ({'equity':120000.},{'cash':99999.},{'marks':{}},{'marks':{'AAA':102.}},{'total_costs':0.},{'positions':True}):
        with pytest.raises(ValueError):
            readiness.verify_closing_valuation(state,dict(payload,**changes),rows)
    with pytest.raises(ValueError): readiness.verify_closing_valuation(state,payload,{})
    state.orders={'test':{'status':'OPEN'}}
    with pytest.raises(ValueError,match='working orders'): readiness.verify_closing_valuation(state,payload,rows)
