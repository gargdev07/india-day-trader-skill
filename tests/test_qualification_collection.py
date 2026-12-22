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

    def test_qualification_raw_collection_does_not_depend_on_daily_watermark(self):
        before=dt.datetime.combine(Q.START,dt.time(12),Q.cal.ist())
        after=dt.datetime.combine(Q.START,dt.time(22,30),Q.cal.ist())
        self.assertIsNone(CLI.qualification_day(before))
        self.assertEqual(CLI.qualification_day(after),Q.START)
        self.assertEqual(CLI.qualification_day(after+dt.timedelta(days=3)),Q.START+dt.timedelta(days=2))

    def test_scheduled_nightly_records_missing_credential_without_prompt(self):
        from india_quant.ops.collection_job import inspect_jobs
        with patch.object(CLI, 'qualification_day', return_value=Q.START), \
                patch.object(vault, 'load', return_value=None), patch.object(CLI, '_ask') as ask, \
                patch.object(CLI.sys.stdin, 'isatty', return_value=True):
            code = CLI.main(['nightly', '--qualification-only', '--unattended',
                             '--data-root', str(self.h['data']), '--history-home', str(self.h['history'])])
        ask.assert_not_called()
        self.assertEqual(code, 1)
        row = inspect_jobs(self.h, dt.datetime.now(Q.cal.ist()))['kotak']
        self.assertEqual((row['state'],row['phase'],row['error_type']), ('FAILED','access token','VaultError'))

    def test_job_records_status_without_exception_contents(self):
        from india_quant.ops.collection_job import CollectionJob, inspect_jobs
        job = CollectionJob(self.h['data']/'live', 'nse')
        with self.assertRaises(ValueError):
            job.run(Mock(side_effect=ValueError('private test value')))
        self.assertNotIn('private test value', job.path.read_text())
        job = CollectionJob(self.h['data']/'live', 'nse')
        self.assertEqual(job.run(lambda: (2, {})), (2, {}))
        status = inspect_jobs(self.h, dt.datetime.now(Q.cal.ist()) + dt.timedelta(days=2))
        self.assertEqual(status['nse']['state'], 'DEGRADED')
        self.assertTrue(status['nse']['overdue'])
        self.assertEqual(status['kotak']['state'], 'NO LAUNCH RECORD')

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

    def test_reference_gaps_are_visible_before_first_prospective_session(self):
        (self.h['data'] / 'processed' / 'manifest.json').write_text(json.dumps({'complete_through': '2026-12-17'}))
        class Clock(dt.datetime):
            @classmethod
            def now(cls,tz=None):return cls(2026,12,22,12,tzinfo=tz)
        with patch.object(Q.dt,'datetime',Clock):
            result = Q.refresh(self.repo, self.h, Q.START, run=Mock())
        self.assertTrue(result['reference_stale'])
        self.assertEqual(result['reference_gaps'], {'2026-12-18': {'cm': 'not_cached', 'fo': 'not_cached'},
                                                    '2026-12-21': {'cm': 'not_cached', 'fo': 'not_cached'}})

    def test_completed_today_exposes_reference_gap_without_opening_frozen_report(self):
        class Clock(dt.datetime):
            @classmethod
            def now(cls,tz=None):return cls(2026,12,22,23,tzinfo=tz)
        (self.h['data'] / 'processed' / 'manifest.json').write_text(json.dumps({'complete_through': '2026-12-17'}))
        runner=Mock()
        with patch.object(Q.dt,'datetime',Clock):
            result=Q.refresh(self.repo,self.h,Q.START,run=runner)
        self.assertEqual(result['expected_sessions'],0)
        self.assertEqual(result['completed_sessions'],1)
        self.assertTrue(result['same_day_pending_audit'])
        self.assertIn('2026-12-22',result['reference_gaps'])
        self.assertEqual(result['state'],'WAITING FOR DATA')
        runner.assert_not_called()

    def test_daily_cli_fallback_reports_coordinator_error(self):
        from india_quant.live import daily, target_daily
        from india_quant import ops
        with patch.object(daily, 'daily', return_value=(daily.OK, None)), patch.object(ops, 'homes', return_value=self.h), \
                patch.object(target_daily, 'main', return_value=1) as target, patch.object(Q, 'refresh', return_value={'state': 'WAITING FOR DATA'}) as refresh:
            self.assertEqual(daily.main(['daily', '--root', str(self.h['data'])]), daily.DEGRADED)
        target.assert_called_once()
        refresh.assert_called_once()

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
        self.assertEqual(result['confirmed_missing_slots'], 9*72)
        runner.assert_not_called()

    def test_changed_lock_input_blocks_run(self):
        (self.repo / 'frozen').write_bytes(b'changed')
        runner = Mock()
        result = Q.refresh(self.repo, self.h, Q.START, run=runner)
        self.assertEqual(result['state'], 'AUDIT ERROR')
        runner.assert_not_called()

    def test_slot_gaps_detect_missing_and_duplicate_even_with_last_bar_present(self):
        first = dt.datetime.combine(Q.START, dt.time(9, 15), Q.cal.ist())
        bars = [first + dt.timedelta(minutes=5*i) for i in range(72)]
        self.assertEqual(Q.slot_gaps(bars, [Q.START]), {})
        bad = bars[:15] + bars[16:] + [bars[-1]]
        self.assertEqual(Q.slot_gaps(bad, [Q.START]), {str(Q.START): {'missing_slots': 1, 'duplicate_slots': True}})

    def test_targeted_gap_planner_does_not_refetch_complete_middle_session(self):
        sessions = Q.cal.trading_days(Q.START, Q.START + dt.timedelta(days=7))[:3]
        with patch.object(Q, 'candle_gaps', return_value={str(sessions[0]): {}, str(sessions[2]): {}}):
            windows = nightly.qualification_windows(self.h['history'], 'RELIANCE', sessions[2])
        self.assertEqual(windows, [(sessions[0], sessions[0]), (sessions[2], sessions[2])])

    def test_competing_monitor_does_not_write_status(self):
        lock = Q.RunLock(self.h['ops'] / 'qualification.lock')
        lock.acquire()
        try:
            result = Q.refresh(self.repo, self.h, Q.START, run=Mock())
            self.assertEqual(result['state'], 'AUDIT ALREADY RUNNING')
            self.assertFalse((self.h['ops'] / 'qualification_status.json').exists())
        finally:
            lock.release()

    def test_incomplete_lock_never_stolen(self):
        path = self.h['ops'] / 'qualification.lock'
        path.parent.mkdir(parents=True)
        path.write_text('{')
        with self.assertRaises(Q.LockHeld):
            Q.RunLock(path).acquire()
        self.assertEqual(path.read_text(), '{')

    def test_locked_daily_cli_does_not_coordinate_or_audit(self):
        from india_quant.live import daily, target_daily
        from india_quant import ops
        with patch.object(daily, 'daily', return_value=(daily.LOCKED, None)), patch.object(ops, 'homes', return_value=self.h), \
                patch.object(target_daily, 'main') as target, patch.object(Q, 'refresh') as refresh:
            self.assertEqual(daily.main(['daily', '--root', str(self.h['data'])]), daily.LOCKED)
        target.assert_not_called()
        refresh.assert_not_called()

    def test_complete_local_recheck_skips_login_and_reports_quality(self):
        from types import SimpleNamespace
        args = SimpleNamespace(history_home=self.h['history'], data_root=self.h['data'],
                               qualification_only=True, date=str(Q.START), cmd='nightly', refetch=False)
        quality = dict(at='', totals={'quarantined': 0, 'no_bhavcopy': 1}, failed_checks={})
        with patch.object(CLI, 'qualification_day', return_value=Q.START), \
                patch.object(CLI, '_access_token') as token, patch.object(nightly.H,'fetch') as fetch, \
                patch.object(Q, 'candle_gaps', return_value={}) as check, \
                patch.object(nightly.Q, 'run', return_value=quality) as verify:
            self.assertEqual(CLI._nightly(args, Mock(), self.h['history']), 1)
        self.assertEqual(check.call_count, 9)
        self.assertEqual(set(verify.call_args.args[2]), set(Q.SYMBOLS))
        token.assert_not_called()
        fetch.assert_not_called()
        status = Q.collection_status(self.h['history'], Q.START)
        self.assertTrue(status['local_recheck'])
        self.assertEqual(status['quality_counts']['no_bhavcopy'], 1)
        self.assertFalse(status['qualification_evidence'])

    def test_local_recheck_with_gap_preserves_last_report(self):
        path = self.h['history']/'quality'/f'qualification-{Q.START}.json'
        path.parent.mkdir(parents=True)
        path.write_text('prior')
        with patch.object(nightly.Q, 'run') as verify:
            self.assertIsNone(nightly.run(None, self.h['history'], self.h['data'], Q.START,
                                          None, qualification_only=True))
        verify.assert_not_called()
        self.assertEqual(path.read_text(), 'prior')

    def test_collection_exit_distinguishes_pending_reference_from_failed_quality(self):
        report = dict(totals={'quarantined': 0}, collection_complete=True, fetch_errors={},
                      skipped={}, quality_pending_dates=[str(Q.START)])
        self.assertEqual(CLI._collection_exit(report, True), 0)
        self.assertEqual(CLI._collection_exit(dict(report, quality_error='ValueError'), True), 1)
        self.assertEqual(CLI._collection_exit(dict(report, totals={'quarantined': 1}), True), 1)
        self.assertEqual(CLI._collection_exit(dict(report, collection_complete=False), True), 1)

    def test_stale_files_include_interior_and_trailing_gaps(self):
        class Clock(dt.datetime):
            @classmethod
            def now(cls,tz=None):return cls(2026,12,24,12,tzinfo=tz)
        gaps = {str(Q.START): {'missing_slots': 1}, '2026-12-23': {'missing_slots': 72}}
        runner = Mock()
        with patch.object(Q.dt, 'datetime', Clock), patch.object(Q, 'latest_candle', return_value=Q.START), \
                patch.object(Q, 'candle_gaps', return_value=gaps):
            status = Q.refresh(self.repo, self.h, dt.date(2026,12,24), run=runner)
        self.assertEqual(status['confirmed_missing_slots'], 9 * 73)
        runner.assert_not_called()

    def test_omitted_stock_checked_even_if_other_candles_complete(self):
        with patch.object(nightly.H, 'fetch') as fetch, patch.object(Q, 'candle_gaps', return_value={}) as check, \
                patch.object(nightly.Q, 'run', return_value={'at':'','totals':{},'failed_checks':{}}):
            report = nightly.run(Mock(requests=0), self.h['history'], self.h['data'], Q.START,
                                 lambda names: ([(s,s) for s in names if s != 'LT'], {}), qualification_only=True)
        fetch.assert_not_called()
        self.assertIn('LT', report['skipped'])
        self.assertEqual(len(report['planned_symbols']), 9)
        self.assertTrue(any('LT' in str(c.args[0]) for c in check.call_args_list))
        self.assertFalse(report['collection_complete'])
        report['collection_complete'] = True
        path = self.h['history']/'quality'/f'qualification-{Q.START}.json'
        path.write_text(json.dumps(report))
        self.assertEqual(Q.collection_status(self.h['history'], Q.START)['state'], 'INCOMPLETE / NOT VERIFIED')
        report['skipped'] = []
        path.write_text(json.dumps(report))
        self.assertEqual(Q.collection_status(self.h['history'], Q.START)['state'], 'CAPTURE REPORT INVALID')

    def test_invalid_mapping_rejected_before_fetch(self):
        for targets in [[('LT','x'),('LT','y')], [('LT','x'),('TCS','x')], [('LT','')], [('OTHER','y')]]:
            with self.subTest(targets=targets), patch.object(nightly.H, 'fetch') as fetch:
                with self.assertRaisesRegex(ValueError, 'mapping'):
                    nightly.run(Mock(), self.h['history'], self.h['data'], Q.START,
                                lambda names: (targets, {}), qualification_only=True)
                fetch.assert_not_called()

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

    def test_collect_before_reference_but_do_not_claim_quality(self):
        (self.h['data']/'processed'/'manifest.json').write_text(json.dumps({'complete_through':'2026-12-17'}))
        with patch.object(nightly.H,'fetch',return_value={'candles':72,'errors':[]}) as fetch, \
                patch.object(nightly.Q,'run') as quality, patch.object(Q,'candle_gaps',side_effect=[{str(Q.START):{}}]*9+[{}]*9):
            r=nightly.run(Mock(requests=9),self.h['history'],self.h['data'],Q.START,
                          lambda names:([(s,s) for s in names],{}),qualification_only=True)
        self.assertEqual(fetch.call_count,9)
        quality.assert_not_called()
        self.assertTrue(r['collection_complete'])
        self.assertFalse(r['qualification_evidence'])
        self.assertEqual(r['quality_pending_dates'],[str(Q.START)])

    def test_existing_candles_are_rechecked_when_reference_arrives_without_refetch(self):
        with patch.object(nightly.H,'fetch') as fetch, patch.object(Q,'candle_gaps',return_value={}), \
                patch.object(nightly.Q,'run',return_value={'at':'','totals':{},'failed_checks':{}}) as quality:
            r=nightly.run(Mock(requests=0), self.h['history'], self.h['data'], Q.START,
                          lambda names: ([(s,s) for s in names],{}),qualification_only=True)
        fetch.assert_not_called()
        quality.assert_called_once()
        self.assertEqual(quality.call_args.args[-2:],(Q.START,Q.START))
        self.assertEqual(r['quality_pending_dates'],[])

    def test_collection_report_missing_and_reported_complete_are_not_qualification(self):
        self.assertEqual(Q.collection_status(self.h['history'],Q.START)['state'],'NO TARGETED CAPTURE REPORT')
        p=self.h['history']/'quality'/f'qualification-{Q.START}.json'
        p.parent.mkdir(parents=True)
        p.write_text(json.dumps({'kind':'qualification-nightly','day':str(Q.START),'collection_complete':True,'quality_pending_dates':[str(Q.START)]}))
        result=Q.collection_status(self.h['history'],Q.START)
        self.assertEqual(result['state'],'REPORTED COMPLETE')
        self.assertFalse(result['qualification_evidence'])


if __name__ == '__main__':
    unittest.main()
