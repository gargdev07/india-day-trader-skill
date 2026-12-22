"""Verify an extracted native Linux replay kit without importing any trading code."""
import hashlib
import json
from pathlib import Path
import sys


def verify(root):
    base = root/'inputs'
    files = list(base.rglob('*'))
    if base.is_symlink() or any(p.is_symlink() for p in files):
        raise ValueError('Unexpected link in replay inputs')
    manifest = json.loads((base/'manifest.json').read_bytes())
    if {p.relative_to(base).as_posix() for p in files if p.is_file()} != set(manifest)|{'manifest.json'}:
        raise ValueError('Input inventory mismatch')
    for name, digest in manifest.items():
        if hashlib.sha256((base/name).read_bytes()).hexdigest() != digest:
            raise ValueError('Input hash mismatch: '+name)
    repo = base/'india-day-trader-skill'
    unit = (root/'scripts/india-quant-replay.service').read_text().splitlines()
    required = {'PrivateNetwork=yes', 'ProtectSystem=strict', 'NoNewPrivileges=yes',
                'ReadOnlyPaths=/inputs', 'User=quant-replay', 'CapabilityBoundingSet=',
                'SystemCallFilter=~socket socketpair connect',
                'ExecStart=/opt/quant-replay/bin/python -I -B /inputs/india-day-trader-skill/scripts/isolated_replay.py'}
    if not required.issubset(unit) or not (repo/'scripts/isolated_replay.py').is_file():
        raise ValueError('Missing service controls or entry point')
    context = json.loads((base/'ops/pbo_context.json').read_bytes())['development_attribution']
    if context['window'] != ['2020-07-01','2025-10-31'] or len(context['candidates']) != 5:
        raise ValueError('Wrong replay scope')
    records = {r['id']:r for r in map(json.loads,(repo/'research/experiments.jsonl').read_bytes().splitlines())}
    for key, ref in context['candidates'].items():
        row = records[ref['record']]
        name = row['trades_file'].replace('\\','/')
        if (row['strategy'] != key or row['period'] != 'development' or row['verdict'] != 'PASS'
                or not name.startswith('../qdata/reports/experiments/')
                or row['trades_sha256'] != ref['trades_sha256']
                or manifest.get(name[3:]) != ref['trades_sha256']):
            raise ValueError('Invalid development evidence: '+key)
    for name in ('cash_eq_adjusted','cash_exit_series_adjusted'):
        with (base/'qdata/processed'/(name+'.parquet')).open('rb') as f:
            if f.read(4) != b'PAR1' or not f.seek(-4,2) or f.read(4) != b'PAR1':
                raise ValueError('Invalid Parquet envelope: '+name)
    return len(manifest)


if __name__ == '__main__':
    count = verify(Path(__file__).resolve().parents[1])
    print(count, 'inputs verified for five development strategies. Simulation has not run.')
    if sys.platform != 'linux':
        print('Linux service availability cannot be checked on this platform.')
