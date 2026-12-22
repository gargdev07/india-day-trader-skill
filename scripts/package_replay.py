"""Build a private offline input snapshot. No trading code is imported on the host."""
import hashlib
import argparse
import json
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT.parent


def inputs():
    context = json.loads((BASE/'ops/pbo_context.json').read_bytes())['development_attribution']
    ledger = ROOT/'research/experiments.jsonl'
    records = {r['id']:r for r in map(json.loads, ledger.read_bytes().splitlines())}
    candidates = context['candidates']
    if len(candidates) != 5:
        raise ValueError('Unexpected shortlist')
    hashes = {}
    for key, ref in candidates.items():
        row = records[ref['record']]
        name = row['trades_file'].replace('\\','/')
        if (not re.fullmatch(r'\.\./qdata/reports/experiments/[A-Za-z0-9_]+\.csv\.gz',name)
                or row['strategy'] != key or row['period'] != 'development'
                or row['trades_sha256'] != ref['trades_sha256']):
            raise ValueError('Invalid development input for '+key)
        hashes[BASE/name[3:]] = ref['trades_sha256']
    if len(hashes) != 5:
        raise ValueError('Duplicate artifacts')
    files = [ledger, ROOT/'research/protocol_lock.json', BASE/'ops/pbo_context.json',
             ROOT/'scripts/isolated_replay.py', *hashes,
             BASE/'qdata/processed/cash_eq_adjusted.parquet',
             BASE/'qdata/processed/cash_exit_series_adjusted.parquet',
             *(ROOT/'india_quant').rglob('*.py'), *(ROOT/'config').glob('*/*.json')]
    for path in sorted(files):
        if path.resolve() != path or not path.is_file():
            raise ValueError('Missing or redirected input: '+str(path))
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if path in hashes and digest != hashes[path]:
            raise ValueError('Trade hash mismatch: '+path.name)
        yield path.relative_to(BASE).as_posix(), data, digest


def build(target, *, linux=False):
    manifest = {}
    with zipfile.ZipFile(target,'x') as output:
        for name, data, digest in inputs():
            if linux:
                name = 'inputs/'+name
            output.writestr(name,data)
            manifest[name] = digest
        if linux:
            output.writestr('inputs/manifest.json',json.dumps(
                {k[len('inputs/'):]:v for k,v in manifest.items()},sort_keys=True))
            for path in ('scripts/india-quant-replay.service','docs/OFFLINE_DEVELOPMENT_REPLAY.md',
                         'scripts/check_linux_inputs.py'):
                data = (ROOT/path).read_bytes().replace(b'\r\n',b'\n')
                output.writestr(path,data)
                manifest[path] = hashlib.sha256(data).hexdigest()
        else:
            output.writestr('manifest.json',json.dumps(manifest,sort_keys=True))
    with zipfile.ZipFile(target) as saved:
        for name, digest in manifest.items():
            if hashlib.sha256(saved.read(name)).hexdigest() != digest:
                raise ValueError('Archive verification failed: '+name)
    print(len(manifest),'verified files. Archive SHA-256:',hashlib.sha256(target.read_bytes()).hexdigest())


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--linux', action='store_true')
    linux = cli.parse_args().linux
    name = 'private-linux-replay.zip' if linux else 'private-development-replay.zip'
    build(BASE/'work'/name, linux=linux)
