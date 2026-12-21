"""research/trial_count.py: the trial count is reproducible and follows its counting rules."""

import importlib.util
import json
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _mod():
    spec = importlib.util.spec_from_file_location("trial_count", REPO / "research" / "trial_count.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class TrialCount(unittest.TestCase):
    def setUp(self):
        self.m = _mod()

    def _chain(self, tmp, recs):
        (tmp / "experiments.jsonl").write_text("\n".join(json.dumps(r) for r in recs) + "\n", encoding="utf-8")

    def test_counting_rules(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            self._chain(tmp, [
                {"id": "E1", "kind": "not_testable", "strategy": "a@1", "variants": 0},
                {"id": "E2", "kind": "development", "strategy": "b@1", "variants": 1},
                {"id": "E3", "kind": "validation", "strategy": "b@1", "variants": 9},
                {"id": "E4", "kind": "revision_development", "strategy": "b@1", "variants": 1},
                {"id": "E5", "kind": "revision_validation", "strategy": "c@1", "variants": 9},
                {"id": "E6", "kind": "reference", "strategy": "c@1", "variants": 1},
                {"id": "E7", "kind": "preregistration", "strategy": "d", "version": "1"},
            ])
            c = self.m.count(tmp)
        by = {r["strategy"]: r for r in c["by_strategy"]}
        self.assertEqual(by["a@1"]["trials"], 0)          # never looked at
        self.assertEqual(by["b@1"]["trials"], 9)          # the largest grid looked at
        self.assertEqual(by["b@1"]["revision_reruns"], 1)
        self.assertEqual(by["c@1"]["trials"], 1)          # a revision's grid is not a new trial
        self.assertEqual(by["d"]["trials"], 0)            # a pre-registration looks at nothing
        self.assertEqual(c["chain_trials"], 10)
        self.assertEqual(c["total_trials"], 10 + c["off_chain_trials"])

    def test_committed_files_are_current(self):
        self.assertEqual(self.m.main(["--check"]), 0)

    def test_partial_news_reruns_preserve_historical_trial_count(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            batch = root / "batch3"
            batch.mkdir()
            for name, strategies in (
                ("news_aware_results_legacy_git_head.json", {"a@1": {"B_material_news": {}, "C_earnings": {}}}),
                ("news_aware_results_only_test.json", {"a@1": {"B_material_news": {}}, "b@1": {"C_deals": {}}}),
            ):
                (batch / name).write_text(json.dumps({"strategies": strategies}), encoding="utf-8")
            news = self.m.off_chain(root)[0]
            self.assertEqual(news["trials"], 3)


if __name__ == "__main__":
    unittest.main()
