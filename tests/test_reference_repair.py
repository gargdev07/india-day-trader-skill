import datetime as dt
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from india_quant.data.store import RawStore
from india_quant.ops import reference_repair as R


class ReferenceRepairTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'qdata'
        self.downloads = Path(temp.name) / 'downloads'
        self.downloads.mkdir()
        manifest = self.root / 'processed' / 'manifest.json'
        manifest.parent.mkdir(parents=True)
        manifest.write_text(json.dumps({'complete_through': '2026-12-17'}))
        self.as_of = dt.date(2026, 12, 22)
        self.rows = R.plan(self.root, self.as_of)['files']

    def test_daily_inbox_validates_batch_and_does_not_reimport(self):
        self.assertIsNone(R.import_inbox_locked(self.root, self.as_of))
        inbox = self.root / 'live' / 'reference-inbox'
        inbox.mkdir(parents=True)
        p = inbox / self.rows[0]['filename']
        p.write_bytes(b'one')
        duplicate = p.with_name(p.stem + ' (1).zip')
        duplicate.write_bytes(b'two')
        with patch.object(R.nse, 'validate', return_value=('udiff', None)):
            with self.assertRaisesRegex(ValueError, 'Conflicting'):
                R.import_inbox_locked(self.root, self.as_of)
            self.assertEqual(R.plan(self.root, self.as_of)['missing_count'], 4)
            duplicate.write_bytes(b'one')
            self.assertEqual(len(R.import_inbox_locked(self.root, self.as_of)['imported']), 1)
            self.assertEqual(R.import_inbox_locked(self.root, self.as_of)['imported'], [])

    def test_plan_only_missing_recent_sessions(self):
        self.assertEqual([(r['date'], r['segment']) for r in self.rows],
                         [(day, seg) for day in ('2026-12-18', '2026-12-21') for seg in ('cm', 'fo')])
        self.assertEqual(R.plan(self.root, self.as_of)['missing_count'], 4)

    def test_today_included_only_after_close(self):
        before = dt.datetime(2026, 12, 22, 12, tzinfo=R.cal.ist())
        after = before.replace(hour=23)
        self.assertEqual(R.plan(self.root, self.as_of, include_closed_today=True, now=before)['missing_count'], 4)
        self.assertEqual(R.plan(self.root, self.as_of, include_closed_today=True, now=after)['missing_count'], 6)

    def test_reimport_identical_payload_restores_damaged_cache_without_overwrite(self):
        row = self.rows[0]
        store = RawStore(self.root)
        key = row['date'] + '.csv.zip'
        first = store.put('nse', 'cm', key, b'original', row['archive_url'])
        old_file = store.root / 'nse' / 'cm' / first['file']
        old_file.write_bytes(b'damaged')
        self.assertEqual(R.plan(self.root, self.as_of)['files'][0]['status'], 'corrupt_or_missing_payload')
        second = store.put('nse', 'cm', key, b'original', row['archive_url'])
        self.assertEqual(second['version'], 2)
        self.assertEqual(old_file.read_bytes(), b'damaged')
        self.assertEqual(store.read('nse', 'cm', key), b'original')

    def test_import_only_planned_file_and_skip_repeated_import(self):
        (self.downloads / self.rows[0]['filename']).write_bytes(b'validated by test double')
        (self.downloads / 'BhavCopy_NSE_CM_0_0_0_20261217_F_0000.csv.zip').write_bytes(b'unrelated')
        with patch.object(R.nse, 'validate', return_value=('udiff', [{}])) as validate:
            first = R.import_missing(self.root, self.as_of, self.downloads)
            second = R.import_missing(self.root, self.as_of, self.downloads)
        self.assertEqual(len(first['imported']), 1)
        self.assertEqual(first['missing_count'], 3)
        self.assertEqual(second['imported'], [])
        validate.assert_called_once()

    def test_wrong_session_zip_rejected_without_raw_publication(self):
        fixture = Path(__file__).parent / 'fx' / 'nse' / 'cm_u_20240705.zip'
        (self.downloads / self.rows[0]['filename']).write_bytes(fixture.read_bytes())
        result = R.import_missing(self.root, self.as_of, self.downloads)
        self.assertTrue(result['errors'])
        self.assertEqual(result['imported'], [])
        self.assertEqual(result['missing_count'], 4)

    def test_conflicting_valid_copies_withhold_import(self):
        filename = self.rows[0]['filename']
        (self.downloads / filename).write_bytes(b'one')
        (self.downloads / (filename[:-4] + ' (1).zip')).write_bytes(b'two')
        with patch.object(R.nse, 'validate', return_value=('udiff', [{}])):
            result = R.import_missing(self.root, self.as_of, self.downloads)
        self.assertTrue(result['errors'])
        self.assertEqual(result['imported'], [])

    def test_import_respects_active_daily_pipeline_lock(self):
        from india_quant.live.runtime import LockHeld, RunLock
        lock = RunLock(self.root / 'live' / 'daily.lock')
        lock.acquire()
        try:
            with self.assertRaises(LockHeld):
                R.import_missing(self.root, self.as_of, self.downloads)
        finally:
            lock.release()


if __name__ == '__main__':
    unittest.main()
