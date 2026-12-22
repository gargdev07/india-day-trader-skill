"""Bounded offline repair of recent official reference files. No network or paper orders."""
import datetime as dt
import re
from pathlib import Path

from .. import calendar as cal
from ..data import nse
from ..data.store import RawStore, StoreError, STATUS_OK
from ..live.runtime import RunLock
from .alerts import last_nightly_session


def source_status(store, segment, day):
    key = f'{day}.csv.zip'
    meta = store.meta('nse', segment, key)
    status = meta.get('status') if meta else 'not_cached'
    if status == STATUS_OK:
        try:
            store.read('nse', segment, key, meta)
        except (OSError, StoreError):
            status = 'corrupt_or_missing_payload'
    return status


def plan(root, as_of, *, max_days=30, include_closed_today=False, now=None):
    """List the exact CM/FO files since the processed watermark, checking raw integrity."""
    watermark = last_nightly_session(root)
    if watermark is None:
        raise ValueError('No processed watermark; use the initial data setup instead')
    now = now or dt.datetime.now(cal.ist())
    if as_of > now.date():
        raise ValueError('Future as-of date prohibited')
    end = as_of - dt.timedelta(days=1)
    if include_closed_today:
        if as_of < now.date():
            end = as_of
        else:
            primary = cal.primary_session(as_of)
            if primary is None:
                raise ValueError(f'No verified NSE calendar for {as_of}')
            session = cal.session(as_of) if primary else None
            if session and session.close and now >= cal.cash_final_close(session):
                end = as_of
    if (end - watermark).days > max_days:
        raise ValueError('Reference lag exceeds bounded repair window; inspect the daily data job')
    store = RawStore(root)
    rows = []
    d = watermark + dt.timedelta(days=1)
    while d <= end:
        expected = cal.primary_session(d)
        if expected is None:
            raise ValueError(f'No verified NSE calendar for {d}')
        if expected:
            for segment in ('cm', 'fo'):
                status = source_status(store, segment, d)
                _, url = nse.url_for(segment, d, 'udiff')
                rows.append({'date': str(d), 'segment': segment, 'status': status,
                             'filename': url.rsplit('/', 1)[-1], 'archive_url': url,
                             'reports_page': 'https://www.nseindia.in/all-reports' + ('-derivatives' if segment == 'fo' else '')})
        d += dt.timedelta(days=1)
    return {'watermark': str(watermark), 'as_of': str(as_of), 'files': rows,
            'missing_count': sum(r['status'] != STATUS_OK for r in rows)}


def import_missing(root, as_of, directory, *, include_closed_today=False):
    """Share the daily pipeline lock so concurrent downloads cannot publish competing raw versions."""
    lock = RunLock(Path(root) / 'live' / 'daily.lock')
    lock.acquire()
    try:
        return _import_missing(root, as_of, directory, include_closed_today=include_closed_today)
    finally:
        lock.release()


def import_inbox_locked(root, as_of):
    """Daily pipeline only. Caller owns daily.lock. An absent inbox disables intake."""
    inbox = Path(root) / 'live' / 'reference-inbox'
    if not inbox.is_dir() or not any(inbox.glob('*.zip')):
        return None
    result = _import_missing(root, as_of, inbox, include_closed_today=True)
    if result['errors']:
        raise ValueError('Reference inbox rejected: ' + ' | '.join(result['errors']))
    return {key: result[key] for key in ('imported', 'missing_count')}


def _import_missing(root, as_of, directory, *, include_closed_today=False):
    """Import only missing sessions from a local folder; validate every selected ZIP before writing any."""
    now = dt.datetime.now(cal.ist())
    initial = plan(root, as_of, include_closed_today=include_closed_today, now=now)
    directory = Path(directory)
    if not directory.is_dir():
        raise ValueError('Import folder does not exist')
    store = RawStore(root)
    selected, errors = [], []
    for row in initial['files']:
        if row['status'] == STATUS_OK:
            continue
        stem = row['filename'][:-4]
        pattern = re.compile(re.escape(stem) + r'(?: \(\d+\))?\.zip')
        candidates = sorted(p for p in directory.glob(stem + '*.zip') if p.is_file() and pattern.fullmatch(p.name))
        if not candidates:
            continue
        payloads = []
        for path in candidates:
            try:
                payload = path.read_bytes()
                fmt, _ = nse.validate(row['segment'], payload, expected_date=dt.date.fromisoformat(row['date']))
                if fmt != 'udiff':
                    raise ValueError('Expected UDiFF report')
                payloads.append((path, payload))
            except (OSError, nse.NSEDataError, ValueError) as exc:
                errors.append(f'{path.name}: {exc}')
        if payloads:
            if any(data != payloads[0][1] for _, data in payloads[1:]):
                errors.append(f"Conflicting valid copies for {row['filename']}; no import performed")
            else:
                selected.append((row, payloads[0][1]))
    imported = []
    if not errors:
        for row, payload in selected:
            meta = store.put('nse', row['segment'], row['date'] + '.csv.zip', payload,
                             row['archive_url'], extra={'retrieved_via': row['reports_page']})
            imported.append({'date': row['date'], 'segment': row['segment'], 'sha256': meta['sha256']})
    result = plan(root, as_of, include_closed_today=include_closed_today, now=now)
    result.update(imported=imported, errors=errors,
                  next_step='python -m india_quant.live daily --root ../qdata --refresh-from-cache --no-target-shadow'
                  if result['files'] and result['missing_count'] == 0 else None)
    return result
