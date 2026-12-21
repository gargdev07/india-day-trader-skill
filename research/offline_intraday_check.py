"""Run the frozen relative-strength experiment on local files, without Python networking.

Run from repository root with `python -I -S research/offline_intraday_check.py`.
Only the existing PyArrow installation and the two local data directories are used.
No automatic package installation, history download, broker access or report overwrite.
"""
import json
import site
import sys
from pathlib import Path


def forbid_external(event, args):
    if event.startswith(('socket.', 'subprocess.')) or event in ('os.system', 'os.startfile', 'os.spawn'):
        raise RuntimeError('Offline research forbids external I/O: ' + event)


def main():
    if not sys.flags.isolated or not sys.flags.no_site:
        raise SystemExit('Use python -I -S to disable startup hooks and user-site initialization')
    sys.addaudithook(forbid_external)
    import socket
    try:
        socket.socket()
    except RuntimeError:
        pass
    else:
        raise RuntimeError('Network guard failed')
    root = Path(__file__).resolve().parents[1]
    sys.path[:0] = [str(root), site.getusersitepackages()]
    from india_quant.research.intraday_relative_strength import evaluate
    history = root.parent / 'market_history' / 'kotak'
    data = root.parent / 'qdata'
    output = root / 'research' / 'reports' / 'intraday_relative_strength_offline_2026-12-21.json'
    if output.exists():
        raise SystemExit('Existing experiment report will not be overwritten')
    report = evaluate(history, data)
    report['execution_context'] = 'isolated local parquet; Python socket and subprocess audit guard; no package installation'
    with output.open('x', encoding='utf-8') as f:
        json.dump(report, f, indent=2)
    print('coverage:', report['coverage'])
    for label, scenario in report['scenarios'].items():
        print(label, {k: {m: v[m] for m in ('trades','gross','fees','net','unresolved','year_net')}
                      for k,v in scenario.items() if k in ('candidate','unconditional','index_direction')}, scenario['checks'])
    print('exploratory_pass:', report['exploratory_pass'])


if __name__ == '__main__':
    main()
