"""Local WSL readiness check. No installs, package imports, network calls or replay."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import zipfile


ARCHIVE_HASH = '80d64d2b321ce0d291892179344c33c073aba124383b3b16832e90fa6bdbfa21'


def verify_kit(path):
    with path.open('rb') as stream:
        digest = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
        if digest.hexdigest() != ARCHIVE_HASH:
            raise ValueError('Archive changed. No extraction performed.')
        with zipfile.ZipFile(stream) as kit:
            with tempfile.TemporaryDirectory() as directory:
                kit.extractall(directory)
                root = Path(directory)
                checker = root/'scripts/check_linux_inputs.py'
                scope = {'__name__':'preflight'}
                exec(compile(checker.read_bytes(), str(checker), 'exec'), scope)
                return scope['verify'](root)


def main():
    if sys.platform != 'linux' or not sys.flags.isolated:
        raise SystemExit('Use Ubuntu python3 -I')
    work = Path(__file__).resolve().parents[2]/'work'
    info = dict(python=sys.version.split()[0], pid1=Path('/proc/1/comm').read_text().strip(),
                architecture=os.uname().machine, root=os.geteuid() == 0,
                commands={k:bool(shutil.which(k)) for k in ('python3.13','systemd-analyze','systemctl','uv')},
                free_mib=shutil.disk_usage('/').free//1048576,
                service_python=Path('/opt/quant-replay/bin/python').is_file(),
                occupied=[p for p in ('/inputs','/output','/opt/quant-replay',
                          '/etc/systemd/system/india-quant-replay.service') if os.path.lexists(p)])
    from importlib.metadata import distributions
    info['packages'] = {d.metadata['Name']:d.version for d in distributions()
                        if (d.metadata.get('Name') or '').lower() in ('numpy','pyarrow','websockets','pip')}
    try:
        info['verified_inputs'] = verify_kit(work/'private-linux-replay.zip')
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        info['archive_error'] = str(exc)
    with tempfile.NamedTemporaryFile(mode='w', dir=work, delete=False) as f:
        json.dump(info, f, indent=2)
    os.replace(f.name, work/'ubuntu-readiness.json')
    print('Saved ubuntu-readiness.json. Verified inputs:',info.get('verified_inputs',0))


if __name__ == '__main__':
    main()
