"""Run with .venv/Scripts/python.exe -I -B scripts/offline_research.py check."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENV = ROOT / '.venv'
LOCK = ROOT / 'requirements-research-win313.lock'


def restrict(event, args):
    if event.startswith(('socket.', 'subprocess.', 'os.spawn', 'os.exec', 'os.startfile')) or event == 'os.system':
        raise PermissionError('Offline research prohibits ' + event)


def inspect_gaps():
    """Read only the previously withheld symbols and dates. No simulations or orders."""
    import datetime as dt
    import json
    import pyarrow.parquet as pq
    from india_quant.research import pbo_portfolio as p
    import hashlib
    ops = ROOT.parent/'ops'
    raw = (ops/'pbo_replay_20261222.json').read_bytes()
    report = json.loads(raw)
    trades, records = p.verified_runs()
    gaps = {}
    for key, row in report['candidates'].items():
        if row['trades_sha256'] != records[key]['trades_sha256'] or row['record'] != records[key]['record']:
            raise ValueError('Replay input changed: '+key)
        if row.get('withheld'):
            gaps[key] = {(m['symbol'],dt.date.fromisoformat(m['date'])) for m in row['missing']}
    if not gaps:
        raise ValueError('No withheld candidates in the source report')
    wanted = set.union(*gaps.values())
    if any(not p.START <= d <= p.END for _,d in wanted):
        raise ValueError('Date outside development interval')
    rows = []
    source = ROOT.parent/'qdata/processed/cash_exit_series_adjusted.parquet'
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    for batch in pq.ParquetFile(source).iter_batches(columns=['symbol','date','series','close','adj_factor','suspect_jump']):
        rows.extend(r for r in batch.to_pylist() if (r['symbol'],r['date']) in wanted)
    eligible = p.add_exit_marks({}, {}, [t for ts in trades.values() for t in ts], rows)
    for key, missing in gaps.items():
        print(key, 'eligible exit-series prices',len(missing & eligible),'of',len(missing),
              'unmatched',len(missing-eligible),'affected symbols',sorted({s for s,d in missing-eligible}))
    print('Distinct symbol-date pairs:',len(wanted),'matched:',len(eligible))
    if digest != hashlib.sha256(source.read_bytes()).hexdigest():
        raise ValueError('Exit prices changed during audit')
    audit = dict(replay_sha256=hashlib.sha256(raw).hexdigest(), source_sha256=digest,
                 checked_at=dt.datetime.now(dt.timezone.utc).isoformat(),
                 matched={k:len(v & eligible) for k,v in gaps.items()})
    import tempfile
    with tempfile.NamedTemporaryFile(mode='w', dir=ops, delete=False) as tmp:
        json.dump(audit,tmp)
    os.replace(tmp.name,ops/'pbo_exit_coverage.json')


def main():
    import site
    if (not sys.flags.isolated or site.ENABLE_USER_SITE or sys.prefix == sys.base_prefix
            or Path(sys.prefix).resolve() != ENV.resolve() or sys.version_info[:2] != (3,13)):
        raise SystemExit('Use the project CPython 3.13 virtual environment with -I')
    for entry in sys.path:
        if 'site-packages' in Path(entry).parts and not Path(entry).resolve().is_relative_to(ENV):
            raise SystemExit('External site-packages detected')
    os.environ.update(INDIA_QUANT_NO_VAULT='1', PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',
                      PIP_CONFIG_FILE=os.devnull, PIP_DISABLE_PIP_VERSION_CHECK='1')
    os.chdir(ROOT)
    sys.addaudithook(restrict)
    command = sys.argv[1:] or ['check']
    if command == ['install']:
        import runpy
        sys.argv = ['pip','--isolated','--disable-pip-version-check','--no-input','install',
                    '--no-index','--only-binary=:all:','--no-deps','--no-compile','--require-hashes',
                    '--find-links',str(ENV/'wheelhouse'),'-r',str(LOCK)]
        runpy.run_module('pip',run_name='__main__')
        return
    from importlib import metadata
    for line in LOCK.read_text(encoding='ascii').splitlines():
        if not line or line.startswith('#'):
            continue
        name, version = line.split()[0].split('==')
        package = metadata.distribution(name)
        if package.version != version or not Path(package.locate_file('')).resolve().is_relative_to(ENV):
            raise SystemExit('Wrong package origin or version for ' + name)
    import numpy, pyarrow.parquet, pytest, websockets
    sys.path.insert(0, str(ROOT))
    from india_quant import safety
    if safety.LIVE_TRADING_ENABLED:
        raise SystemExit('Live trading flag enabled')
    if command == ['check']:
        import socket
        try:
            socket.socket()
        except PermissionError:
            print('Python socket creation denied as expected')
        else:
            raise SystemExit('Socket guard failed')
        print('Verified pinned research environment:', sys.prefix)
    elif command == ['gaps']:
        inspect_gaps()
    elif command == ['short-etf']:
        from india_quant.research.short_etf import run
        report = run(ROOT.parent)
        print(report['forward'])
        for label, scenario in report['scenarios'].items():
            print(label,scenario['fold_wins'],scenario['screen_checks'])
            for key, row in scenario['full'].items():
                print(key,row['metrics']['total_return_pct'],row['metrics']['max_drawdown_pct'],row['metrics']['sharpe'],row['fees'])
    elif command == ['forward-history']:
        from india_quant.ops.alerts import last_nightly_session
        from india_quant.research.momentum_history import forward
        from india_quant import calendar as cal
        import datetime as dt
        data = ROOT.parent/'qdata'
        through = last_nightly_session(data)
        if not through or through>=dt.datetime.now(cal.ist()).date():
            raise ValueError('Expected a completed prior session')
        print(forward(data,through))
    elif command == ['history']:
        import json
        from india_quant.data.atomic import publish_text
        from india_quant.research.momentum_history import audit
        report = audit(ROOT.parent)
        publish_text(ROOT.parent/'ops/momentum_history.json',json.dumps(report,allow_nan=False,indent=2))
        for key,row in report['strategies'].items():
            print(key,{**row,'skipped':len(row['skipped'])})
    elif command == ['pullback']:
        from india_quant.research.pullback_costs import study
        print(study(ROOT.parent))
    elif command == ['test']:
        raise SystemExit(pytest.main(['-q','--disable-warnings','--tb=short',
            'tests/test_reference_repair.py','tests/test_qualification_collection.py',
            'tests/test_release_dashboard.py',
            'tests/test_daily_reliability.py::Runs::test_invalid_inbox_stops_daily_before_watermark_update',
            'tests/test_daily_reliability.py::Runs::test_all_fresh_is_ok_and_reproducible',
            'tests/test_broker_recovery.py','tests/test_kotak_account.py',
            'tests/test_etf_risk_balance.py',
            'tests/test_selection_diagnostics.py','tests/test_momentum_history.py',
            'tests/test_loss_review.py','tests/test_market_context.py',
            'tests/test_qualification_evidence.py','tests/test_pbo_replay_integrity.py',
            'tests/test_pbo_observation_context.py','tests/test_intraday_qualification.py']))
    else:
        raise SystemExit('Choose install, check, gaps, history, forward-history, short-etf, pullback or test')


if __name__ == '__main__':
    main()
