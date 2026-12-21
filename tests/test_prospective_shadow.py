from india_quant.research.prospective_shadow import summarize


def test_only_new_complete_clean_signal_trade_is_counted():
    plan={'anchor_seq':1,'first_eligible_date':'2026-12-22','definitions':{'trend_pullback@1':'fp'}}
    def e(seq,kind,day,**p):
        return {'seq':seq,'kind':kind,'payload':{'strategy':'trend_pullback','key':'trend_pullback|ABC','date':day,**p}}
    fresh={'fresh':True,'index_current':True,'cash':'2026-12-22','index_last':'2026-12-22'}
    events=[e(1,'shadow_signal','2026-12-22',taken=True,freshness=fresh,lookback_crosses_holdout_gap=False),
            e(2,'shadow_exit','2026-12-22',net=999,r_net=9,entry_date='2026-12-21'),
            e(3,'shadow_signal','2026-12-22',taken=True,freshness=fresh,lookback_crosses_holdout_gap=True,key='gap'),
            e(4,'shadow_signal','2026-12-22',taken=True,freshness=fresh,lookback_crosses_holdout_gap=False),
            e(5,'shadow_session_done','2026-12-22'),e(6,'shadow_entry','2026-12-23',signal_session='2026-12-22'),
            e(7,'shadow_exit','2026-12-23',net=50,r_net=.5,entry_date='2026-12-23'),e(8,'shadow_session_done','2026-12-23'),
            e(9,'shadow_signal','2026-12-24',taken=True,freshness=fresh,lookback_crosses_holdout_gap=False)]
    a=summarize(events,plan,'2026-12-24');r=a['candidates']['trend_pullback@1']
    assert a['sessions']==['2026-12-22','2026-12-23']
    assert r['signals']==2 and r['gap_signals']==1 and r['eligible_signals']==1
    assert r['entries']==r['closed']==1 and r['net_inr']==50 and r['avg_net_r']==.5
    assert a['promotion_allowed'] is False


def test_no_new_data_never_displays_zero_profit():
    plan={'anchor_seq':0,'first_eligible_date':'2026-12-22','definitions':{'trend_pullback@1':'fp'}}
    a=summarize([],plan,'2026-12-23');r=a['candidates']['trend_pullback@1']
    assert r['status']=='AWAITING_NEW_SESSIONS' and r['net_inr'] is None and r['avg_net_r'] is None
