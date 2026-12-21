import datetime as dt
from india_quant import calendar as cal
from india_quant.live import target_daily as m


def test_plan_requires_observation_before_replacement():
    d=dt.date(2026,12,1); evidence={'captures':['2026-11-30']}
    assert m.plan(evidence,d,True,True)[0]==['observe','capture']
    assert m.plan(evidence,d,True,False)[0]==[]
    assert m.plan({'captures':['2026-12-01']},d,True,True)[0]==[]
    assert m.plan(None,d,True,False)[0]==['capture']
    assert m.plan(None,d,False,True)[0]==[]
    assert m.plan(dict(evidence,unreconciled_sessions=['2026-11-30']),d,True,True)[0]==[]


def test_missed_cash_session_blocks_automatic_resume():
    d=dt.date(2026,12,7)
    evidence={'captures':['2026-12-03']}
    actions,reason=m.plan(evidence,d,False,True)
    assert not actions and '2026-12-04' in reason
    assert m.plan(dict(evidence,accounted_sessions=['2026-12-04']),d,False,True)[0]==['observe']


def test_weekend_and_stale_data_are_read_only(tmp_path):
    for day in (dt.date(2026,12,19),dt.date(2026,12,18)):
        r=m.run(tmp_path,{},dt.datetime.combine(day,dt.time(21),cal.ist()),execute=True,
                invoke=lambda args: (_ for _ in ()).throw(AssertionError('must not execute')))
        assert r['state']=='waiting' and not list(tmp_path.iterdir())


def test_recorder_targets_are_loaded_from_verified_prior_capture(tmp_path):
    from india_quant.paper.ledger import Ledger
    from india_quant.strategy import registry
    from india_quant.live.target_book import TARGET
    from india_quant.live.target_shadow import SETUP
    s=registry.get('mom2_plain'); p=tmp_path/'live'/'target_shadow'/s.definition.key()/'shadow.sqlite'
    l=Ledger(p);when=dt.datetime(2026,11,2,16,tzinfo=cal.ist()).isoformat()
    l.append(when,SETUP,{'strategy':s.definition.key()})
    l.append(when,TARGET,{'key':s.definition.key(),'fingerprint':s.definition.fingerprint(),'date':'2026-11-02','targets':[{'symbol':'OUTSIDE_TOP'}]})
    l.close()
    names,errors=m.required_symbols(tmp_path,dt.date(2026,11,3))
    assert names==['OUTSIDE_TOP'] and not errors
    names,errors=m.required_symbols(tmp_path,dt.date(2026,11,2))
    assert not names and errors


def test_withdrawn_candidate_keeps_held_symbol_recording_only(tmp_path,monkeypatch):
    from india_quant.paper.ledger import Ledger
    from india_quant.strategy import registry
    from india_quant.live.target_book import TARGET
    from india_quant.live.target_shadow import SETUP
    s=registry.get('mom2_plain');p=tmp_path/'live'/'target_shadow'/s.definition.key()/'shadow.sqlite'
    l=Ledger(p);when=dt.datetime(2026,11,2,16,tzinfo=cal.ist()).isoformat()
    l.append(when,SETUP,{'strategy':s.definition.key()})
    l.append(when,TARGET,{'key':s.definition.key(),'fingerprint':s.definition.fingerprint(),'date':'2026-11-02',
                          'targets':[{'symbol':'TARGET_ONLY'}]})
    l.close()
    monkeypatch.setattr(m.target_shadow,'require_paper_candidate',lambda s: (_ for _ in ()).throw(ValueError('withdrawn')))
    class HeldState:
        def apply(self,event):pass
        def open_positions(self):return {'HELD':{'qty':1}}
    monkeypatch.setattr(m,'State',HeldState)
    names,issues=m.required_symbols(tmp_path,dt.date(2026,11,3))
    assert names==['HELD'] and 'held-position recording only' in issues[0]


def test_quote_files_require_closed_recorder_and_matching_follower(tmp_path):
    import json
    day=dt.date(2026,12,18);now=dt.datetime.combine(day,dt.time(21),cal.ist()); finished=dt.datetime.combine(day,dt.time(16),cal.ist()).isoformat()
    h={k:tmp_path/k for k in ('feed','intraday','news')}
    raw=h['feed']/str(day);norm=h['intraday']/'normalized'/str(day)
    for p in (raw,norm,h['news']):p.mkdir(parents=True)
    name='frames-001.jsonl';(raw/name).write_text('{}\n');(norm/name).write_text('{}\n');(h['news']/'events.jsonl').write_text('{}\n')
    (raw/'status.json').write_text(json.dumps({'state':'stopped: until reached','written':finished,'connected':False}))
    assert m.quote_paths(h,day,now)==[]
    t={'at':finished,'market_time':dt.datetime.combine(day,dt.time(15,30),cal.ist()).isoformat(),'files':[name],'health':{'status':'ok'}}
    (h['intraday']/'telemetry.json').write_text(json.dumps(t))
    assert m.quote_paths(h,day,now)==[norm/name]
    t['files']=[];(h['intraday']/'telemetry.json').write_text(json.dumps(t))
    assert m.quote_paths(h,day,now)==[]


def test_coordinator_captures_only_current_verified_month_start(tmp_path,monkeypatch):
    import json
    d=dt.date(2026,12,1); now=dt.datetime.combine(d,dt.time(21),cal.ist())
    (tmp_path/'processed').mkdir();(tmp_path/'validated'/'cm').mkdir(parents=True)
    (tmp_path/'processed'/'manifest.json').write_text(json.dumps({'complete_through':str(d),'datasets':{'cash':str(d)}}))
    (tmp_path/'validated'/'cm'/(str(d)+'.parquet')).touch()
    monkeypatch.setattr(m,'quote_paths',lambda *args:[])
    calls=[]
    result=m.run(tmp_path,{},now,execute=True,invoke=lambda args:calls.append(args) or 0)
    assert len(calls)==3 and all(c[0]=='capture' and c[-1]==str(d) for c in calls)
    assert all(v['completed']==['capture'] for v in result['strategies'].values())


def test_supervisor_extends_top_with_target_symbols(monkeypatch,tmp_path):
    from india_quant.ops.supervisor import Supervisor
    from india_quant.ops import homes
    h=homes();h['data']=tmp_path
    monkeypatch.setattr(m,'required_symbols',lambda *args:(['OUTSIDE_TOP'],[]))
    s=Supervisor(h=h,top=10,clock=lambda:dt.datetime(2026,12,18,8,tzinfo=cal.ist()))
    cmd=s.commands()['live']
    assert cmd[cmd.index('--top')+1]=='10'
    assert cmd[cmd.index('--symbols')+1]=='OUTSIDE_TOP'


def test_closing_integrity_blocks_resume():
    d=dt.date(2026,12,1)
    evidence={'captures':['2026-11-30'],'valuation_integrity_issues':{'2026-11-30':'cash mismatch'}}
    actions,reason=m.plan(evidence,d,True,True)
    assert not actions and 'closing valuation' in reason
