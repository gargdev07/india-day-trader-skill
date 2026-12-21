"""Chronological comparison on development data with prior-calibrated exposure."""
import argparse
import datetime as dt
import json
from pathlib import Path

from . import variance_managed as model, variance_audit


def evaluate(bars):
    folds = []
    for year in range(2021, 2026):
        start = dt.date(year, 1, 1)
        end = min(model.END, dt.date(year, 12, 31))
        training_start = max(model.START, dt.date(year - 1, 1, 1))
        training_end = start - dt.timedelta(days=1)
        train = model.simulate(bars, start=training_start, end=training_end)
        ref = model.simulate(bars, start=training_start, end=training_end, passive=True)
        vol = ref['metrics']['volatility_pct']
        if vol <= 0 or train['metrics']['volatility_pct'] <= 0:
            raise ValueError('cannot calibrate comparator from zero volatility')
        allocation = min(model.MAX_WEIGHT, model.MAX_WEIGHT * train['metrics']['volatility_pct'] / vol)
        outcomes = {}
        for name, passive, w in [('managed', False, model.MAX_WEIGHT),
                                 ('full_passive', True, model.MAX_WEIGHT),
                                 ('prior_calibrated_passive', True, allocation)]:
            result = model.simulate(bars, start=start, end=end, passive=passive, passive_weight=w)
            audit = variance_audit.reconcile(bars, result, passive=passive, passive_weight=w)
            outcomes[name] = {'metrics': result['metrics'], 'audit': audit}
        folds.append({'year': year, 'calibration_window': [str(training_start), str(training_end)],
                      'passive_allocation': allocation, 'outcomes': outcomes})
    return {'evidence': 'chronological_development_only', 'reset_each_fold': True, 'folds': folds}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('output already exists')
    report = evaluate(model.load_bars(args.root))
    with args.output.open('x', encoding='utf-8') as f:
        json.dump(report, f, indent=2)
    for fold in report['folds']:
        print(fold['year'], {k: (v['metrics']['total_return_pct'], v['metrics']['max_drawdown_pct'], v['metrics']['sharpe']) for k, v in fold['outcomes'].items()})


if __name__ == '__main__':
    main()
