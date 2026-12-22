import json
from pathlib import Path
import runpy
import unittest


launcher = runpy.run_path(str(Path(__file__).resolve().parents[1]/'scripts/ubuntu_replay.py'))


class UbuntuLauncherTests(unittest.TestCase):
    def test_isolation(self):
        cmd = launcher['command'](Path('/opt/staging'))
        for prop in ('DynamicUser=yes','PrivateNetwork=yes','ProtectSystem=strict',
                     'NoNewPrivileges=yes','CapabilityBoundingSet=',
                     'BindReadOnlyPaths=/opt/staging/inputs:/inputs',
                     'BindReadOnlyPaths=/opt/staging/libs:/run/replay-libs',
                     'SystemCallFilter=~socket socketpair connect','InaccessiblePaths=-/mnt'):
            self.assertIn('--property='+prop, cmd)
        compile(launcher['CHILD'],'service','exec')

    def test_bad_archive(self):
        with self.assertRaisesRegex(ValueError,'SHA-256'):
            launcher['unpack'](b'bad',launcher['SNAPSHOT'],None)

    def test_reject_partial_or_mismatched_result(self):
        refs = {str(i):dict(record=str(i),trades_sha256='hash') for i in range(5)}
        ctx = dict(candidates=refs,window=['2020-07-01','2025-10-31'])
        rows = {k:dict(v,open=0,offered=3,closed=2,refused=1,account=dict(total_return_pct=2),
                       control=dict(total_return_pct=1),excess_return_pct=1) for k,v in refs.items()}
        def check():
            return launcher['validate'](json.dumps(dict(ctx,candidates=rows,capital=100000)),ctx)
        self.assertEqual(len(check()),5)
        original = rows['0']
        for change in (dict(withheld=True),dict(record='old'),dict(open=1),
                       dict(excess_return_pct=10),dict(refused=0)):
            rows['0'] = dict(original,**change)
            with self.assertRaises(ValueError):
                check()
        del rows['0']
        with self.assertRaises(ValueError):
            check()


if __name__ == '__main__':
    unittest.main()
