"""Independent rank audit on the five frozen development grids. Never opens a holdout."""
from bisect import bisect_left
from collections import Counter
import itertools
import math
from statistics import fmean

from . import runner as R, stats as S, data as D, experiments as X
from .prospective_shadow import CANDIDATES


def ranks(variants, lo, hi, blocks=10, purge=False):
    """Recount folds via direct midranks. Optional purge removes every boundary crosser."""
    if blocks < 2 or blocks % 2 or (hi-lo).days+1 < blocks or len(variants)<2:
        raise ValueError('Invalid grid or calendar')
    ends = [b for _,b in S.time_blocks(lo,hi,blocks)]
    groups = {}
    removed = 0
    for key, trades in sorted(variants.items()):
        groups[key] = [[] for _ in ends]
        for t in trades:
            d, e, r = t['signal_date'], t['exit_date'], t['r_net']
            if not lo <= d <= e <= hi or not math.isfinite(r):
                raise ValueError('Invalid date or return')
            i = bisect_left(ends,d)
            if purge and e > ends[i]:
                removed += 1
                continue
            groups[key][i].append(r)
    counts = Counter()
    winners = Counter()
    for train in itertools.combinations(range(blocks),blocks//2):
        test = sorted(set(range(blocks))-set(train))
        def scores(idx):
            result = {}
            for key, buckets in groups.items():
                sample = [r for i in idx for r in buckets[i]]
                if not sample:
                    raise ValueError('Empty fold')
                result[key] = fmean(sample)
            return result
        a,b = scores(train),scores(test)
        best = max(a,key=a.get)
        winners[best] += 1
        counts['tied_train'] += sum(v==a[best] for v in a.values())>1
        counts['below_or_equal'] += sum(v<b[best] for v in b.values()) <= sum(v>b[best] for v in b.values())
        counts['negative'] += b[best]<0
        counts['splits'] += 1
    return dict(counts,pbo=round(counts['below_or_equal']/counts['splits'],4),
                removed=removed,winners=dict(winners))


def audit(root):
    if X.verify():
        raise ValueError('Experiment chain failed')
    protocol,sha = R.load_protocol()
    lo,hi,_ = D.periods(protocol)['development']
    records = X.read()
    ds = D.load(root,protocol,'development')
    results = {}
    for key in CANDIDATES:
        s = R.registry.REGISTRY[key]()
        ref = next(r for r in reversed(records) if r.get('strategy')==key
                   and r.get('kind') in ('revision_validation','validation'))
        if (ref['protocol_sha256']!=sha or ref['fingerprint']!=s.definition.fingerprint()
                or ref['engine_version']!=R.sim.ENGINE_VERSION or ref['period']!='development'):
            raise ValueError('Record mismatch: '+key)
        grid = R.variants_for(s,protocol['grids'][s.definition.id])
        trials = {name:R.run(R.variant_of(s,ov) if ov else s,ds,protocol) for name,ov in grid}
        sens = {k:S.summary(v)['avg_r_net'] for k,v in trials.items()}
        if sens!=ref['metrics']['sensitivity']:
            raise ValueError('Variant returns changed: '+key)
        baseline = ranks(trials,lo,hi)
        if baseline['pbo']!=ref['metrics']['pbo']['pbo']:
            raise ValueError('Independent score disagrees: '+key)
        results[key] = dict(record=ref['id'],standard=baseline,purged=ranks(trials,lo,hi,purge=True),
                            variants=sens, data_hash_match=all(ds.manifest.get(k)==v for k,v in ref['data'].items()
                                                              if k.endswith('_sha256')))
        print(key,baseline['pbo'],results[key]['purged']['pbo'],flush=True)
    return dict(window=[str(lo),str(hi)],protocol=sha,candidates=results)
