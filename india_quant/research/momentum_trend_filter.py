"""Fixed development-only stock trend filter for the existing momentum ranking."""
import argparse
import datetime as dt
import json
import math
from dataclasses import replace
from pathlib import Path

from ..strategy.momentum_v2 import Mom2LowVol
from . import data, runner, target_replay

START, END = dt.date(2020, 7, 1), dt.date(2025, 10, 31)


class MomentumTrendFilter(Mom2LowVol):
    # Same family ID for the existing sleeve policy, distinct fingerprint;
    # intentionally not included in registry or strategy status.
    DEFINITION = replace(Mom2LowVol.DEFINITION, version='research-trend-filter-1',
                         name='Momentum with individual trend filter (research only)',
                         params=Mom2LowVol.DEFINITION.params + (('trend_days', 200),),
                         entry=Mom2LowVol.DEFINITION.entry + ' Require positive score and close above trailing 200-session SMA.',
                         risks='Exploratory revision; development data previously inspected. Not registered or approved.')

    def _score(self, i, f, ctx):
        n = self.definition.p['trend_days']
        if i < self.definition.p['lookback'] or i >= len(f['c']):
            return None
        history = f['c'][i-self.definition.p['lookback']:i+1]
        if any(not math.isfinite(p) or p <= 0 for p in history):
            return None
        score = super()._score(i, f, ctx)
        if score is None or not math.isfinite(score) or score <= 0:
            return None
        if f['c'][i] <= sum(f['c'][i-n+1:i+1])/n:
            return None
        return score


class MomentumAffordable(Mom2LowVol):
    """Point-in-time affordability screen for the fixed diagnostic account."""
    DEFINITION = replace(Mom2LowVol.DEFINITION, version='research-affordable-1',
                         name='Momentum with raw-price affordability (research only)',
                         params=Mom2LowVol.DEFINITION.params + (('max_raw_close',1750.),),
                         entry=Mom2LowVol.DEFINITION.entry + ' Require latest raw close in (0, 1750] INR before ranking.',
                         risks='Fixed INR 100,000 diagnostic account; not registered or approved.')

    def select(self, day, snapshot, ctx):
        allowed={}
        for symbol,(i,bars,features) in snapshot.items():
            raw=bars[i].get('cr')
            if (type(raw) in (int,float) and math.isfinite(raw) and 0<raw<=self.definition.p['max_raw_close']):
                allowed[symbol]=(i,bars,features)
        return super().select(day,allowed,ctx)


def screen(result, baseline, comparator):
    metrics = result['account']
    controls = [baseline['account'], comparator['metrics']]
    if any((m['start'], m['end']) != (metrics['start'], metrics['end']) for m in controls):
        raise ValueError('comparison windows differ')
    checks = {'complete': str(result['covered_through']) == str(END) and not result['stopped']
              and not result['missing_sessions'] and not result['stale_marks'] and not result['corporate_action_assumptions'],
              'return': all(metrics['total_return_pct'] > m['total_return_pct'] for m in controls),
              'sharpe': metrics['sharpe'] is not None and all(m['sharpe'] is not None and metrics['sharpe'] > m['sharpe'] for m in controls),
              'drawdown': all(metrics['max_drawdown_pct'] <= m['max_drawdown_pct'] for m in controls)}
    return checks


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--reports', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--corrected-baseline', type=Path, required=True, help='Corrected archive-session LowVol attribution report')
    p.add_argument('--rule', choices=('trend','affordable'), default='trend')
    p.add_argument('--paired-robustness', action='store_true', help='Record equity path and compare with independently reconciled fixed ETF controls')
    a = p.parse_args(argv)
    if a.output.exists(): p.error('refusing to overwrite an experiment')
    protocol, _ = runner.load_protocol()
    if END > data.periods(protocol)['development'][2]: p.error('outside development period')
    baseline = json.loads(a.corrected_baseline.read_text())['mom2_lowvol']
    comparator = json.loads((a.reports/'etf_risk_balance_2026-12-19.json').read_text())['scenarios']['base']['full']['equity']
    print('Loading existing development data', flush=True)
    ds = data.load(a.root, protocol, 'development')
    strategy = MomentumAffordable() if a.rule=='affordable' else MomentumTrendFilter()
    print('Replaying fixed candidate',strategy.definition.key(), flush=True)
    result = target_replay.replay(a.root, ds, strategy, START, END,
                                  diagnostic_position_cap=2.5, public_event_guards=True,
                                  event_guard_profile=4, monthly_portfolio_streak=True, include_exposure_path=a.paired_robustness)
    if result.get('additional_archive_sessions') != baseline.get('additional_archive_sessions'):
        p.error('archive-session baseline differs from candidate replay')
    if str(result['covered_through']) == str(END):
        checks = screen(result, baseline, comparator)
    else:
        checks = {'complete': False}
    report = {'evidence':'exploratory_development_only','candidate':result,'baseline':baseline['account'],
              'comparator':comparator['metrics'],'screen':checks,'exploratory_pass':all(checks.values())}
    if a.paired_robustness and checks.get('complete'):
        from . import portfolio_robustness as robust, etf_risk_balance as etf, portfolio
        path=[(dt.date.fromisoformat(result['account']['start']),100000.)]+[
            (dt.date.fromisoformat(r['date']),r['nav']) for r in result['exposure_path']]
        if portfolio.metrics(path,100000.) != result['account']:
            raise ValueError('candidate daily path failed reconciliation')
        previous=json.loads((a.reports/'etf_risk_balance_2026-12-19.json').read_text())
        bars=etf.load_bars(a.root)
        paired={}
        for label,bps,mult in [('base',5,1),('stress',20,2)]:
            control=etf.simulate(bars,'equity',slippage_bps=bps,fee_multiplier=mult)
            recorded=previous['scenarios'][label]['full']['equity']
            if any(control[k]!=recorded[k] for k in ('metrics','fees','turnover')):
                raise ValueError('saved ETF control did not reproduce')
            eq=etf.reconcile(bars,control,slippage_bps=bps,fee_multiplier=mult,include_equity=True)['equity']
            paired[label]=robust.evaluate(path,eq)
        report['paired_robustness']=paired
        report['robustness_note']='Development-only diagnosis on repeatedly inspected data; not independent validation. Only ETF cost sensitivity varies.'
        print('Paired robustness',[(k,round(v['relative_total_pct'],2),v['outperforming_months'],v['months']) for k,v in paired.items()],flush=True)
    with a.output.open('x', encoding='utf-8') as f: json.dump(report, f, indent=2, default=str)
    print('Candidate', result['account'], 'screen', checks, 'stop', result['stopped'], flush=True)


if __name__ == '__main__': main()
