"""Paired monthly robustness diagnostic on already-inspected development accounts."""
import argparse
import datetime as dt
import hashlib
import json
import math
import random
from pathlib import Path

from . import etf_risk_balance as etf, portfolio

CAPITAL = 100000.
BLOCKS = (3, 6, 12)
DRAWS = 2000
SEED = 20261220
SOURCES = {'mom2_plain': 'exposure_benchmark_plain_high52_2026-12-20.json',
           'mom2_high52': 'exposure_benchmark_plain_high52_2026-12-20.json',
           'mom2_lowvol': 'exposure_benchmark_lowvol_2026-12-20.json'}


def month_pairs(stock, control):
    if not stock or not control or [d for d, _ in stock] != [d for d, _ in control]:
        raise ValueError('different daily session dates')
    if any(a[0] >= b[0] for a, b in zip(stock, stock[1:])):
        raise ValueError('unordered or repeated sessions')
    if any(not math.isfinite(v) or v <= 0 for series in (stock, control) for _, v in series):
        raise ValueError('invalid account mark')
    # The first point is the opening capital, not an extra month of returns.
    prior_s, prior_c = stock[0][1], control[0][1]
    months = {}
    for (d, s), (_, c) in zip(stock[1:], control[1:]):
        months[d.strftime('%Y-%m')] = (s,c)
    out = []
    for month,(s,c) in months.items():
        out.append({'month':month, 'stock_return':s/prior_s-1, 'control_return':c/prior_c-1,
                    'relative_log_return':math.log(s/prior_s)-math.log(c/prior_c)})
        prior_s,prior_c=s,c
    return out


def block_diagnostic(values, block, draws=DRAWS, seed=SEED):
    """Moving-block resampling preserves the within-block month order and pairing."""
    if (type(block) is not int or not 1 <= block <= len(values) or type(draws) is not int or draws < 2
            or any(not math.isfinite(v) for v in values)):
        raise ValueError('invalid block diagnostic inputs')
    rng = random.Random(seed)
    samples = []
    n = len(values)
    for _ in range(draws):
        sample = []
        while len(sample) < n:
            j = rng.randrange(n-block+1)
            sample.extend(values[j:j+block])
        samples.append(100*math.expm1(12*sum(sample[:n])/n))
    samples.sort()
    return {'block_months':block,'draws':draws,'seed':seed,
            'relative_annualized_pct_p025':samples[int(.025*(draws-1))],
            'relative_annualized_pct_median':samples[int(.5*(draws-1))],
            'relative_annualized_pct_p975':samples[int(.975*(draws-1))],
            'resamples_positive_fraction':sum(x>0 for x in samples)/draws}


def evaluate(stock, control):
    rows = month_pairs(stock, control)
    values = [r['relative_log_return'] for r in rows]
    return {'months':len(rows), 'outperforming_months':sum(v>1e-12 for v in values),
            'underperforming_months':sum(v < -1e-12 for v in values),
            'relative_total_pct':100*math.expm1(sum(values)),
            'relative_annualized_pct':100*math.expm1(12*sum(values)/len(values)),
            'monthly':rows, 'block_resampling':[block_diagnostic(values,b) for b in BLOCKS]}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True);p.add_argument('--reports',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args(argv)
    if a.output.exists():p.error('refusing to overwrite')
    def read(name):
        raw=(a.reports/name).read_bytes()
        hashes[name]=hashlib.sha256(raw).hexdigest()
        return json.loads(raw)
    hashes={}; saved=read('etf_risk_balance_2026-12-19.json')
    print('Reconstructing development ETF controls from local bars',flush=True)
    bars=etf.load_bars(a.root)
    controls={}
    for label,bps,mult in [('base',5,1),('stress',20,2)]:
        c=etf.simulate(bars,'equity',slippage_bps=bps,fee_multiplier=mult)
        previous=saved['scenarios'][label]['full']['equity']
        if any(c[k]!=previous[k] for k in ('metrics','fees','turnover')):
            raise ValueError('stored control did not reproduce')
        audit=etf.reconcile(bars,c,slippage_bps=bps,fee_multiplier=mult,include_equity=True)
        controls[label]=audit['equity']
    result={'evidence':'development_diagnostic_only','limitations':'Paired monthly resampling of previously inspected data; not a predictive confidence interval, independent validation, or stress test of stock execution. Stock paths retain their original costs while only control costs vary. Serial regime shifts and permanent risk suspensions make stationary resampling assumptions weak.', 'inputs_sha256':hashes,'candidates':{}}
    for sid,name in SOURCES.items():
        baseline=read(name)[sid]
        initial=dt.date.fromisoformat(baseline['account']['start'])
        stock=[(initial,CAPITAL)]+[(dt.date.fromisoformat(r['date']),r['nav']) for r in baseline['path']]
        if stock[-1][0]!=etf.END or portfolio.metrics(stock,CAPITAL)!=baseline['account']:
            raise ValueError('saved stock path did not reconcile')
        result['candidates'][sid]={label:evaluate(stock,control) for label,control in controls.items()}
        print(sid,[(label,round(v['relative_total_pct'],2),v['outperforming_months'],v['months']) for label,v in result['candidates'][sid].items()],flush=True)
    with a.output.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)


if __name__=='__main__': main()
