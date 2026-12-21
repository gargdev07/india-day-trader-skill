"""Offline collection and qualification monitor; cannot approve a strategy or submit an order."""
import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from .. import calendar as cal
from ..data.atomic import publish_text
from .alerts import last_nightly_session

START, END = dt.date(2026, 12, 22), dt.date(2027, 6, 30)
LOCK = 'research/intraday_qualification_execution_window_lock_2026-12-21.json'
SCRIPT = 'research/intraday_qualification_execution_window.py'
SYMBOLS = ('RELIANCE', 'HDFCBANK', 'ICICIBANK', 'INFY', 'TCS', 'SBIN', 'AXISBANK', 'LT')


def required_symbols(day):
    return SYMBOLS if START <= day <= END else ()


def latest_candle(path):
    """Metadata only: freshness, not proof of complete candle coverage."""
    if not path.is_file():
        return None
    import pyarrow.parquet as pq
    metadata = pq.ParquetFile(path).metadata
    maxima = []
    for n in range(metadata.num_row_groups):
        group = metadata.row_group(n)
        col = next((group.column(i) for i in range(group.num_columns)
                    if group.column(i).path_in_schema == 't'), None)
        if col is None or col.statistics is None or not col.statistics.has_min_max:
            return None
        maxima.append(col.statistics.max.astimezone(cal.ist()).date())
    return max(maxima, default=None)


def refresh(repo, h, as_of, *, run=subprocess.run):
    """Publish a mutable operational status, not an immutable evidence report until data is available."""
    repo = Path(repo)
    status = {'as_of': str(as_of), 'checked_at': dt.datetime.now(cal.ist()).isoformat(),
              'state': 'AWAITING PROSPECTIVE DATA', 'approved': False,
              'window_start': str(START), 'window_end': str(END), 'missing': [], 'latest_candles': {}}
    def save():
        p = h['ops'] / 'qualification_status.json'
        p.parent.mkdir(parents=True, exist_ok=True)
        publish_text(p, json.dumps(status, indent=2) + '\n')
        return status

    try:
        if as_of > dt.datetime.now(cal.ist()).date():
            raise ValueError('Future as-of date prohibited')
        lock_bytes = (repo / LOCK).read_bytes()
        lock = json.loads(lock_bytes)
        if (lock['prospective_from'], lock['prospective_to']) != (str(START), str(END)):
            raise ValueError('Frozen window mismatch')
        if not lock['files'] or any(hashlib.sha256((repo / name).read_bytes()).hexdigest() != digest
                                     for name, digest in lock['files'].items()):
            raise ValueError('Frozen input hash mismatch')
        status['lock_verified'] = True
        daily = last_nightly_session(h['data'])
        status['daily_through'] = str(daily) if daily else None
        end = min(END, as_of - dt.timedelta(days=1))
        sessions = list(cal.trading_days(START, end)) if end >= START else []
        status['expected_sessions'] = len(sessions)
        status['latest_expected_session'] = str(sessions[-1]) if sessions else None
        if not sessions:
            return save()
        for sym in (*SYMBOLS, 'NIFTY_50'):
            latest = latest_candle(h['history'] / '5min' / (sym + '.parquet'))
            status['latest_candles'][sym] = str(latest) if latest else None
            if latest is None or latest < sessions[-1]:
                status['missing'].append(sym)
        if daily is None or daily < sessions[-1]:
            status['missing'].append('NSE daily reference')
        if status['missing']:
            status['state'] = 'WAITING FOR DATA'
            return save()
        # The frozen runner reads these exact local roots; never silently audit a different dataset.
        if (h['data'].resolve() != (repo.parent / 'qdata').resolve() or
                h['history'].resolve() != (repo.parent / 'market_history' / 'kotak').resolve()):
            raise ValueError('Frozen runner requires its registered data roots')
        report = repo / 'research' / 'reports' / f'intraday_qualification_execution_window_prospective_{as_of}.json'
        if not report.exists():
            status['state'] = 'RUNNING OFFLINE AUDIT'
            save()
            result = run([sys.executable, '-I', '-S', str(repo / SCRIPT), 'prospective', '--as-of', str(as_of)],
                         cwd=repo, timeout=1800, check=False)
            if result.returncode:
                raise RuntimeError(f'Frozen audit exit code {result.returncode}')
        evidence = json.loads(report.read_text(encoding='utf-8'))
        if (evidence.get('mode') != 'prospective' or evidence.get('start') != str(START)
                or evidence.get('end') != str(end) or evidence.get('approved') is not False
                or evidence.get('lock_sha256') != hashlib.sha256(lock_bytes).hexdigest()):
            raise ValueError('Existing evidence report does not match frozen audit')
        status.update(state='REPORT AVAILABLE', report=report.name,
                      candidates={key: value['status'] for key, value in evidence['candidates'].items()})
    except Exception as exc:
        status.update(state='AUDIT ERROR', error=f'{type(exc).__name__}: {exc}')
    return save()
