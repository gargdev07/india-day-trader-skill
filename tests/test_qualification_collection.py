import datetime as dt
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from india_quant.ops import qualification as Q
from india_quant.broker.kotak import __main__ as CLI, nightly, vault


class CollectionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.repo = base / 'repo'
        self.h = {'ops': base / 'ops', 'data': base / 'qdata', 'history': base / 'market_history' / 'kotak'}
        lock = self.repo / Q.LOCK
        lock.parent.mkdir(parents=True)
        (self.repo / 'frozen').write_bytes(b'unchanged')
        lock.write_text(json.dumps({'prospective_from': str(Q.START), 'prospective_to': str(Q.END),
                                    'files': {'frozen': hashlib.sha256(b'unchanged').hexdigest()}}))
        manifest = self.h['data'] / 'processed' / 'manifest.json'
        manifest.parent.mkdir(parents=True)
        manifest.write_text(json.dumps({'complete_through': str(Q.START)}))

    def test_same_day_only_after_close_and_publication(self):
        self.assertLess(CLI.nightly_day(self.h['data'], Q.START, now=dt.time(12)), Q.START)
        self.assertEqual(CLI.nightly_day(self.h['data'], Q.START, now=dt.time(22, 30)), Q.START)

    def test_no_unattended_credential_prompt(self):
        with patch.object(vault, 'load', return_value=None), patch.object(CLI.sys.stdin, 'isatty', return_value=False), patch.object(CLI, '_ask') as ask:
            with self.assertRaises(vault.VaultError):
                CLI._access_token()
            ask.assert_not_called()

    def test_no_report_before_first_completed_session(self):
        runner = Mock()
        result = Q.refresh(self.repo, self.h, Q.START, run=runner)
        self.assertEqual(result['state'], 'AWAITING PROSPECTIVE DATA')
        self.assertTrue(result['lock_verified'])
        runner.assert_not_called()

    def test_missing_data_does_not_create_dated_report(self):
        class Clock(dt.datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2026, 12, 23, 1, tzinfo=tz)
        runner = Mock()
        with patch.object(Q.dt, 'datetime', Clock), patch.object(Q, 'latest_candle', return_value=None):
            result = Q.refresh(self.repo, self.h, Q.START + dt.timedelta(days=1), run=runner)
        self.assertEqual(result['state'], 'WAITING FOR DATA')
        self.assertEqual(set(result['missing']), set(Q.SYMBOLS) | {'NIFTY_50'})
        runner.assert_not_called()

    def test_changed_lock_input_blocks_run(self):
        (self.repo / 'frozen').write_bytes(b'changed')
        runner = Mock()
        result = Q.refresh(self.repo, self.h, Q.START, run=runner)
        self.assertEqual(result['state'], 'AUDIT ERROR')
        runner.assert_not_called()

    def test_targeted_fetch_only_prospective_five_minute_data(self):
        client = Mock(requests=0)
        with patch.object(nightly, 'liquid_members') as broad, patch.object(nightly.H, 'stored_range', return_value=None), \
                patch.object(nightly.H, 'fetch', return_value={'candles': 72, 'errors': []}) as fetch, \
                patch.object(nightly.Q, 'run', return_value={'at': '', 'totals': {}, 'failed_checks': {}}), \
                patch.object(nightly, 'check_daily') as daily:
            nightly.run(client, self.h['history'], self.h['data'], Q.START,
                        lambda names: ([(s, s) for s in names], {}), qualification_only=True)
        broad.assert_not_called()
        daily.assert_not_called()
        self.assertEqual(fetch.call_count, 9)
        self.assertTrue(all(c.args[4:7] == ('5min', Q.START, Q.START) for c in fetch.call_args_list))
        self.assertTrue((self.h['history'] / 'quality' / f'qualification-{Q.START}.json').exists())


if __name__ == '__main__':
    unittest.main()
