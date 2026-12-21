import datetime as dt
from india_quant import calendar as cal
from india_quant.ops import release_view as V, registry as R
from india_quant.strategy import registry, sim


def test_evidence_is_version_specific_and_stale_is_explicit():
    key='mom2_plain@1';d=registry.REGISTRY[key]().definition
    rec={'id':'E1','kind':'revision_development','strategy':key,'fingerprint':d.fingerprint(),
         'engine_version':sim.ENGINE_VERSION,'protocol_sha256':'test','verdict':'FAIL','checks':[{'name':'costs','pass':False}],
         'metrics':{'avg_r_net':-.1,'trades':20}}
    rows=V.evidence_rows([rec,dict(rec,strategy='mom2_plain@99',verdict='PASS')],'test',chain_ok=True)
    row=next(r for r in rows if r['key']==key)
    assert row['stages']['development']['verdict']=='FAIL'
    assert row['stages']['development']['current_engine_definition_protocol']
    assert row['stages']['development']['failed_checks']==['costs']
    assert row['stages']['validation'] is None
    row=next(r for r in V.evidence_rows([rec],'different',chain_ok=True) if r['key']==key)
    assert not row['stages']['development']['current_engine_definition_protocol']
    row=next(r for r in V.evidence_rows([rec],'test',chain_ok=False) if r['key']==key)
    assert not row['stages']['development']['current_engine_definition_protocol']


def test_catalog_monthly_route_version_status_and_missing_ledger(tmp_path):
    cat=R.catalog()
    entries=[e for e in cat if e['venue']==R.MONTHLY_SHADOW]
    assert {e['id'] for e in entries}==set(V.CANDIDATES)
    for e in entries:
        assert e['registry_status']=='PAPER_ACTIVE'
        rec=R._monthly_shadow(e,dt.date(2026,12,18),{'data':tmp_path})
        assert not rec['evaluated'] and 'no monthly paper ledger' in rec['reason']
    for e in cat:
        if e['version']!='runtime':
            assert e['registry_status']==(registry.status_for(registry.REGISTRY[e['key']]().definition) or 'UNREVIEWED_VERSION')


def test_release_view_reads_but_does_not_create_files(tmp_path,monkeypatch):
    monkeypatch.setattr(V.readiness,'assess',lambda root,s,now,**kw:{'strategy':s.definition.key(),'ready':False,'checks':{}})
    r=V.build({'data':tmp_path},dt.datetime(2026,12,20,21,tzinfo=cal.ist()))
    assert len(r['monthly'])==3 and not any(x['ready'] for x in r['monthly'])
    assert len(r['research'])==len(registry.keys()) and r['chain_ok']
    assert not list(tmp_path.iterdir())


def test_diagnostics_missing_files_are_missing_not_zero(tmp_path):
    r=V.development_reports(tmp_path)
    assert r['portfolio']==[] and r['benchmark_return_pct'] is None and r['intraday']==[]

def test_monthly_detail_does_not_read_intraday_book(tmp_path, monkeypatch):
    from india_quant.ops import api
    from india_quant.paper.ledger import Ledger
    key = "mom2_plain@1"
    p = tmp_path / "live" / "target_shadow" / key / "shadow.sqlite"
    p.parent.mkdir(parents=True)
    ledger = Ledger(p)
    try:
        # The precise ledger event signature is tested by the paper engine;
        # test missing/empty monthly records here, never intraday attribution.
        pass
    finally:
        ledger.close()
    def forbidden(*args, **kw):
        raise AssertionError("monthly detail must not read intraday book")
    monkeypatch.setattr(api, "_book_lifecycle", forbidden)
    monkeypatch.setattr(R, "collect", lambda *args: {"strategies": []})
    result = api.strategy(key, dt.date(2026, 12, 18), {"data": tmp_path})
    assert result["entry"]["venue"] == R.MONTHLY_SHADOW
    assert result["trades"] == [] and result["performance"]["net_inr"] is None
    assert "Monthly portfolio" in result["performance"]["note"]

def test_holdout_nested_base_metrics_and_exact_version_history(monkeypatch):
    key="mom2_plain@1"; d=registry.REGISTRY[key]().definition
    base={"id":"E1","kind":"holdout","strategy":key,"fingerprint":d.fingerprint(),
          "engine_version":sim.ENGINE_VERSION,"protocol_sha256":"test","verdict":"FAIL",
          "metrics":{"base":{"trades":20,"avg_r_net":-.2,"profit_factor":.8}},
          "checks":[{"name":"net edge","pass":False,"rule":">0","value":-.2}]}
    rows=V.evidence_rows([base],"test",chain_ok=True)
    row=next(x for x in rows if x["key"]==key)
    assert row["stages"]["holdout"]["trades"]==20
    assert row["stages"]["holdout"]["avg_r_net"]==-.2
    monkeypatch.setattr(V.experiments,"read",lambda:[base,dict(base,id="E2",strategy="mom2_plain@99")])
    monkeypatch.setattr(V.experiments,"verify",lambda:[])
    monkeypatch.setattr(V.runner,"load_protocol",lambda:({},"test"))
    evidence=V.strategy_evidence(key)
    assert len(evidence["runs"])==1 and evidence["chain_ok"]
    assert evidence["runs"][0]["checks"][0]["rule"]==">0"
    assert evidence["runs"][0]["metrics"]["trades"]==20
    assert evidence["runs"][0]["current"]
    assert V.strategy_evidence("unknown@runtime")["registered"] is False

def test_dated_diagnostics_never_attach_to_untested_version():
    assert V.strategy_diagnostics("mom2_plain@1")["kind"]=="monthly"
    assert V.strategy_diagnostics("mom2_plain@99") is None
    assert V.strategy_diagnostics("gap_and_go@1")["kind"]=="intraday"
    assert V.strategy_diagnostics("gap_and_go@99") is None
    assert V.strategy_diagnostics("intraday_orb@runtime")["kind"]=="intraday"

def test_failure_summary_does_not_count_historical_or_duplicate_checks():
    rec={"verdict":"FAIL","current_engine_definition_protocol":True,"failed_checks":["cost","cost"]}
    rows=[{"stages":{"development":rec}},{"stages":{"development":dict(rec,current_engine_definition_protocol=False)}}]
    result=V.failure_summary(rows)["development"]
    assert result["counts"]=={"FAIL":1,"HISTORICAL":1}
    assert result["failed_checks"]==[{"check":"cost","versions":1}]
