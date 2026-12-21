"""Pure, fail-closed qualification metrics; never authorizes a strategy."""
from collections import defaultdict
import hashlib
import random
from pathlib import Path

REPO=Path(__file__).resolve().parents[2]
FROZEN_FILES=('india_quant/research/intraday_retest.py','india_quant/research/intraday_redesigns.py',
              'india_quant/research/afternoon_direction.py','india_quant/intraday/research.py',
              'india_quant/intraday/strategies.py','india_quant/protection.py','india_quant/costs.py',
              'india_quant/data/candle_quality.py','india_quant/calendar.py','config/intraday/intraday.json',
              'config/paper/execution.json','config/costs/zerodha_nse.json','config/costs/nse_statutory.json',
              'india_quant/research/intraday_qualification.py','research/intraday_qualification_run.py',
              'research/PREREG_INTRADAY_QUALIFICATION_2026-12-21.md')


def fingerprints(root=REPO):
    return {p:hashlib.sha256((Path(root)/p).read_bytes()).hexdigest() for p in FROZEN_FILES}


def evaluate(trades, skipped, regime, *, coverage_ok, window_complete):
    n=len(trades); net=sum(t['net_r'] for t in trades); days=defaultdict(list)
    for t in trades:days[t['date']].append(t['net_r'])
    clusters=[(sum(v),len(v)) for _,v in sorted(days.items())]; ci=None
    if len(clusters)>=20:
        rng=random.Random(20261221); samples=[]
        for _ in range(5000):
            picked=rng.choices(clusters,k=len(clusters)); samples.append(sum(x[0] for x in picked)/sum(x[1] for x in picked))
        samples.sort(); ci=[samples[250],samples[4750]]
    regimes={k:sum(regime.get(t['date'])==k for t in trades) for k in ('up','down','flat')}
    def leave_one_out(key):
        groups=defaultdict(list)
        for t in trades:groups[key(t)].append(t['net_r'])
        return len(groups)>=2 and all(n>len(v) and net-sum(v)>0 for v in groups.values())
    unresolved=sum(bool(t.get('unresolved')) for t in skipped)
    checks={'fixed_window_complete':window_complete,'coverage_complete':coverage_ok,'minimum_200_trades':n>=200,
            'minimum_20_trade_dates':len(days)>=20,'two_regimes':regimes['up']>=20 and regimes['down']>=20,
            'positive_net_mean':n>0 and net>0,'positive_day_cluster_lower':ci is not None and ci[0]>0,
            'not_single_symbol':leave_one_out(lambda t:t['symbol']),
            'not_single_month':leave_one_out(lambda t:t['date'].strftime('%Y-%m')),'zero_unresolved':unresolved==0}
    return {'trades':n,'trade_dates':len(days),'unresolved':unresolved,'avg_net_r':net/n if n else None,
            'day_cluster_90pct':ci,'regime_trades':regimes,'checks':checks,'historical_pass':all(checks.values())}
