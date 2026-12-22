"""Local checkpoints for collection commands, including failures before a report exists."""
import datetime as dt
import json
from pathlib import Path

from .. import calendar as cal
from ..data.atomic import publish_text


class CollectionJob:
    def __init__(self, directory, kind):
        self.path = Path(directory) / (kind + '-collection.json')
        self.record = {'job': kind, 'started': dt.datetime.now(cal.ist()).isoformat()}

    def save(self, state):
        self.record.update(state=state, updated=dt.datetime.now(cal.ist()).isoformat())
        try:
            publish_text(self.path, json.dumps(self.record) + '\n')
        except OSError:
            print('Could not save local collection checkpoint')

    def phase(self, name):
        self.record['phase'] = name
        self.save('RUNNING')

    def run(self, fn):
        self.phase('startup')
        try:
            result = fn()
            code = result[0] if isinstance(result, tuple) else result
        except BaseException as exc:
            # Never persist exception text, request URLs, credentials or command lines.
            self.record['error_type'] = type(exc).__name__
            self.save('FAILED')
            raise
        self.record['exit_code'] = code
        self.save({0:'FINISHED', 2:'DEGRADED', 3:'LOCKED'}.get(code, 'FAILED'))
        return result


def inspect_jobs(h, now):
    result = {}
    for kind, root, hour in [('nse', h['data'] / 'live', 21), ('kotak', h['history'], 22)]:
        due = now.replace(hour=hour, minute=30, second=0, microsecond=0)
        if now < due:
            due -= dt.timedelta(days=1)
        job = CollectionJob(root, kind)
        try:
            row = json.loads(job.path.read_text(encoding='utf-8'))
            started = dt.datetime.fromisoformat(row['started'])
            if row['job'] != kind or started > now or not isinstance(row['state'], str):
                raise ValueError
            result[kind] = {k:row.get(k) for k in ('state','started','phase','error_type','exit_code')}
            result[kind]['overdue'] = started < due
        except FileNotFoundError:
            result[kind] = {'state':'NO LAUNCH RECORD'}
        except (OSError, ValueError, KeyError, TypeError):
            result[kind] = {'state':'INVALID LAUNCH RECORD'}
    return result
