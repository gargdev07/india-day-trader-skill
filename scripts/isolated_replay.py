"""Only for an offline, unprivileged Linux container with the snapshot mounted at /inputs."""
import hashlib
import json
import os
from pathlib import Path
import sys


def require_isolation():
    if sys.platform != 'linux' or not sys.flags.isolated or os.geteuid() == 0:
        raise RuntimeError('Requires isolated Python in an unprivileged Linux container')
    status = dict(line.split(':',1) for line in Path('/proc/self/status').read_text().splitlines())
    if (int(status['CapEff'],16) or int(status['NoNewPrivs']) != 1
            or {p.name for p in Path('/sys/class/net').iterdir()} != {'lo'}
            or any(not os.statvfs(p).f_flag & os.ST_RDONLY for p in ('/', '/inputs'))):
        raise RuntimeError('Requires read-only mounts, no capabilities, no new privileges and loopback only')


def main():
    require_isolation()
    base = Path('/inputs')
    manifest = json.loads((base/'manifest.json').read_bytes())
    if {p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file()} != set(manifest)|{'manifest.json'}:
        raise ValueError('Unexpected snapshot contents')
    for name, digest in manifest.items():
        path = base/name
        if path.resolve() != path or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError('Changed snapshot input: '+name)
    os.environ['INDIA_QUANT_NO_VAULT'] = '1'
    sys.path.insert(0,str(base/'india-day-trader-skill'))
    from india_quant import safety
    from india_quant.research import pbo_portfolio
    from india_quant.ops.release_view import replay_rows
    if safety.LIVE_TRADING_ENABLED:
        raise RuntimeError('Live execution must remain disabled')
    import tempfile
    context = json.loads((base/'ops/pbo_context.json').read_bytes())['development_attribution']
    with tempfile.TemporaryDirectory(dir='/tmp') as folder:
        result = pbo_portfolio.evaluate(base/'qdata')
        name = 'pbo_replay_exit_series_20261222.json'
        raw = json.dumps(result,default=str,allow_nan=False,indent=2).encode()
        (Path(folder)/name).write_bytes(raw)
        rows = replay_rows(Path(folder),base/'qdata',context)
        if any(r.get('withheld') for r in rows):
            raise ValueError('Incomplete development replay')
        with (Path('/output')/name).open('xb') as dest:
            dest.write(raw)


if __name__ == '__main__':
    main()
