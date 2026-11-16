"""The gap_and_go confirmatory harness keeps to its pre-registration (research/PREREGISTRATION_GAP_AND_GO.md, E00335)."""

import hashlib
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research"))

import gap_and_go_confirm as G                                   # noqa: E402
from india_quant.research import experiments as E                # noqa: E402


class Preregistration(unittest.TestCase):
    def test_document_is_the_registered_one(self):
        sha = hashlib.sha256(G.PREREG.read_bytes()).hexdigest()
        self.assertTrue(sha.startswith(G.PREREG_SHA))
        rec = [r for r in E.read() if r["kind"] == "preregistration" and r["strategy"] == "gap_and_go"]
        self.assertEqual(rec[-1]["sha256"], sha)

    def test_grid_and_base_are_as_registered(self):
        self.assertEqual(len(G.GRID), 36)
        self.assertIn(G.BASE, G.GRID)
        self.assertEqual(G.BASE, {"gap_min_pct": 2.0, "target_r": 2.0, "last_entry": "11:00"})
        self.assertEqual(len(G.SEEN), 50)

    def test_base_variant_is_the_library_rule(self):
        from india_quant.strategy import registry
        lib = registry.get("gap_and_go", "1").definition.p
        for k, v in G.BASE.items():
            self.assertEqual(lib[k], v)

    def test_variant_changes_only_its_parameters(self):
        from india_quant.strategy import registry
        G.variant_rule({"gap_min_pct": 3.0, "target_r": 3.0, "last_entry": "12:00"})
        self.assertEqual(registry.get("gap_and_go", "1").definition.p["gap_min_pct"], 2.0)   # the registry is untouched


if __name__ == "__main__":
    unittest.main()
