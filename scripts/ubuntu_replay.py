"""WSL Ubuntu 24.04. Stage verified inputs and run a transient, unprivileged offline job."""
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import urllib.request
import zipfile


BASE = Path(__file__).resolve().parents[2]
WORK = BASE/'work'
REPORT = 'pbo_replay_exit_series_20261222.json'
SNAPSHOT = '80d64d2b321ce0d291892179344c33c073aba124383b3b16832e90fa6bdbfa21'
# PyPI CPython 3.12 Linux x86_64 wheel, storage key (BLAKE2b-256), SHA-256.
WHEELS = (
    ('numpy-2.2.2-cp312-cp312-manylinux_2_17_x86_64.manylinux2014_x86_64.whl',
     '5b7365d2f0b698df1731e851e3295eb29a5ab8aa06f763f7e4188647a809578d',
     '0349b025e15ea9d05c3d63f9657707a4e1d471128a3b1d876c095f328f8ff7f0'),
    ('pyarrow-23.0.1-cp312-cp312-manylinux_2_28_x86_64.whl',
     '2ca5da83046273d990f256cb79796a190bbf7ec999269705ddc609403f8c6b06',
     '813d99f31275919c383aab17f0f455a04f5a429c261cc411b1e9a8f5e4aaaa05'),
    ('websockets-16.0-cp312-cp312-manylinux1_x86_64.manylinux_2_28_x86_64.manylinux_2_5_x86_64.whl',
     '182971729b4671f21e1eaa5d6573031ab810ad2936c8175f03f97f3ff164c802',
     '9b5aca38b67492ef518a8ab76851862488a478602229112c4b0d58d63a7a4d5c'),
)


def unpack(data, digest, folder):
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('SHA-256 mismatch. Extraction refused.')
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        archive.extractall(folder)


def stage_packages(folder):
    for name, key, digest in WHEELS:
        print('Preparing', name.split('-')[0], flush=True)
        url = f'https://files.pythonhosted.org/packages/{key[:2]}/{key[2:4]}/{key[4:]}/{name}'
        cache = WORK/name
        if cache.is_file():
            data = cache.read_bytes()
        else:
            with urllib.request.urlopen(url, timeout=90) as response:
                data = response.read(64 * 1024 * 1024)
        unpack(data, digest, folder)
        if not cache.exists():
            with cache.open('xb') as stream:
                stream.write(data)


CHILD = """
import contextlib, pathlib, runpy, sys
sys.path.insert(0, '/run/replay-libs')
with contextlib.redirect_stdout(sys.stderr):
    runpy.run_path('/inputs/india-day-trader-skill/scripts/isolated_replay.py', run_name='__main__')
sys.stdout.buffer.write((pathlib.Path('/output')/sys.argv[1]).read_bytes())
"""


def command(stage):
    stage = stage.as_posix()
    properties = [
        'DynamicUser=yes', 'NoNewPrivileges=yes', 'CapabilityBoundingSet=',
        'PrivateNetwork=yes', 'PrivateTmp=yes', 'PrivateDevices=yes',
        'ProtectSystem=strict', 'ProtectHome=yes', 'RestrictNamespaces=yes',
        'InaccessiblePaths=-/mnt', 'SystemCallFilter=~socket socketpair connect',
        'SystemCallErrorNumber=EPERM', 'RuntimeMaxSec=1h',
        f'BindReadOnlyPaths={stage}/inputs:/inputs',
        f'BindReadOnlyPaths={stage}/libs:/run/replay-libs',
        'TemporaryFileSystem=/output:mode=1777,size=8M',
    ]
    return ['/usr/bin/systemd-run','--quiet','--wait','--pipe','--collect','--unit=iq-dev-replay',
            '--setenv=OPENBLAS_NUM_THREADS=1','--setenv=OMP_NUM_THREADS=1',
            *('--property='+p for p in properties),
            '/usr/bin/python3','-I','-B','-S','-c',CHILD,REPORT]


def validate(raw, context):
    report = json.loads(raw)
    rows = report['candidates']
    if (report['window'] != context['window'] or report['capital'] != 100000
            or len(rows) != 5 or set(rows) != set(context['candidates'])):
        raise ValueError('Unexpected scope')
    for key, row in rows.items():
        ref = context['candidates'][key]
        if (row.get('withheld') or row['open'] != 0 or row['closed']+row['refused'] != row['offered']
                or row['record'] != ref['record'] or row['trades_sha256'] != ref['trades_sha256']):
            raise ValueError('Incomplete or stale result: '+key)
        if round(row['account']['total_return_pct']-row['control']['total_return_pct'],2) != row['excess_return_pct']:
            raise ValueError('Benchmark mismatch: '+key)
    return rows


def main():
    if (sys.platform != 'linux' or os.geteuid() != 0 or sys.version_info[:2] != (3,12)
            or not sys.flags.isolated or not sys.flags.no_site or os.uname().machine != 'x86_64'
            or Path('/proc/1/comm').read_text().strip() != 'systemd'):
        raise RuntimeError('Expected the checked Ubuntu systemd environment with Python 3.12 -I -S')
    if any(os.path.lexists(p) for p in ('/inputs','/output','/run/replay-libs')):
        raise RuntimeError('Mount points occupied. No existing directories will be reused.')
    destination = BASE/'ops'/REPORT
    if os.path.lexists(destination):
        raise FileExistsError('Existing report preserved')
    os.umask(0o022)
    with tempfile.TemporaryDirectory(dir='/opt', prefix='quant-stage-') as name:
        stage = Path(name)
        unpack((WORK/'private-linux-replay.zip').read_bytes(), SNAPSHOT, stage)
        stage_packages(stage/'libs')
        print('Starting isolated Linux development replay', flush=True)
        job = subprocess.run(command(stage), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8'}, stdin=subprocess.DEVNULL)
        log = job.stderr.decode(errors='replace')
        print(log, end='')
        (WORK/'ubuntu-replay.log').write_text(log)
        job.check_returncode()
        context = json.loads((BASE/'ops/pbo_context.json').read_bytes())['development_attribution']
        rows = validate(job.stdout,context)
        with tempfile.NamedTemporaryFile(dir=destination.parent,delete=False) as f:
            f.write(job.stdout)
        try:
            os.link(f.name,destination)
        finally:
            Path(f.name).unlink(missing_ok=True)
        print('Saved', len(rows), 'development results. No trading enabled.')


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        with (WORK/'ubuntu-replay.log').open('a',encoding='utf8') as log:
            print(type(error).__name__, str(error), file=log)
        raise
