from india_quant.ops.release_view import research_triage, gate_work


def test_triage_does_not_promote_or_count_historical_failure():
    def row(key, avg, checks, current=True):
        return {'key':key,'status':'REJECTED','stages':{'development':{'current_engine_definition_protocol':current,'verdict':'FAIL','avg_r_net':avg,'failed_checks':['profit factor (net)']},'validation':{'current_engine_definition_protocol':current,'verdict':'FAIL','failed_checks':checks}}}
    result = research_triage([row('a',-.1,['PBO (CSCV)']),row('b',.02,['bootstrap lower 5 %']),row('c',-.2,[],False)])
    assert [x['key'] for x in result['nonpositive_development']] == ['a']
    assert [x['key'] for x in result['positive_development_but_failed']] == ['b']
    assert [x['key'] for x in result['pbo_only_validation']] == ['a']
    assert [x['key'] for x in result['other_validation_failures']] == ['b']
    assert gate_work('broker_route') == 'Engineering / release lock'
    assert gate_work('shadow_observations') == 'Prospective paper evidence'


def test_superseded_display_is_not_a_registry_status_change():
    from india_quant.ops.registry import catalog
    entries = catalog()
    prior = [e for e in entries if e['display_status'] == 'SUPERSEDED_VERSION']
    assert len(prior) == 9
    assert all(e['registry_status'] == 'UNREVIEWED_VERSION' and e['superseded_by'] for e in prior)
    assert not any(e['display_status'] == 'UNREVIEWED_VERSION' for e in entries)
