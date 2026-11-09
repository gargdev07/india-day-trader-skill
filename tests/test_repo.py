import json
import os
import re
import unittest

from _load import ROOT

SKILLS = ["trader-scanner", "trader-news", "trader-entry", "trader-exit", "trader-timemachine",
          "trader-risk", "trader-budget", "trader-broker", "trader-alerts", "trader-analyst",
          "trader-flows", "trader-backtest", "trader-goal", "trader-research"]
# skills on the way to an order carry the safety block
ORDER_PATH = ["trader-scanner", "trader-entry", "trader-exit", "trader-timemachine", "trader-budget",
              "trader-risk", "trader-broker", "trader-alerts", "trader-backtest", "trader-goal"]
# US-only things the port replaced; none may come back outside the README's comparison table
US_ONLY = ["Alpaca", "alpaca", "place_stock_order", "EDGAR", "nasdaqtrader", "New York", "NYSE",
           "trader-pelosi", "TSLA", "sec_user_agent"]


def frontmatter(path):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return (m.group(1) if m else ""), text


def text_files():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "fx")]
        for f in files:
            if f.endswith((".md", ".py", ".json")) or f == "LICENSE":
                yield os.path.join(base, f)


class Repo(unittest.TestCase):
    def test_every_skill_folder_at_the_root(self):
        found = sorted(d for d in os.listdir(ROOT) if os.path.isfile(os.path.join(ROOT, d, "SKILL.md")))
        self.assertEqual(found, sorted(SKILLS))

    def test_frontmatter_name_and_description(self):
        for s in SKILLS:
            fm, text = frontmatter(os.path.join(ROOT, s, "SKILL.md"))
            self.assertIn("name: %s\n" % s, fm + "\n", s)
            self.assertRegex(fm, r"description: ", s)
            self.assertGreater(len(fm), 200, "%s description is too thin" % s)
            self.assertGreater(len(text.splitlines()), 60, s)

    def test_order_path_skills_carry_the_safety_rule(self):
        for s in ORDER_PATH:
            _, text = frontmatter(os.path.join(ROOT, s, "SKILL.md"))
            low = " ".join(text.lower().split())
            for must in ("not financial advice", "explicit yes", "dry run", "never paste a password"):
                self.assertIn(must, low, "%s: %s" % (s, must))

    def test_plugin_manifest(self):
        with open(os.path.join(ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8") as fh:
            plugin = json.load(fh)
        self.assertEqual(plugin["name"], "india-day-trader-skill")
        self.assertEqual(plugin["skills"], "./")
        with open(os.path.join(ROOT, ".claude-plugin", "marketplace.json"), encoding="utf-8") as fh:
            market = json.load(fh)
        self.assertEqual(market["plugins"][0]["name"], plugin["name"])

    def test_readme_lists_every_skill(self):
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
            readme = fh.read()
        for s in SKILLS:
            self.assertIn("/" + s, readme, s)
        self.assertIn("Jake Schincariol", readme)  # MIT: the original's credit stays

    def test_license_keeps_the_original_notice(self):
        with open(os.path.join(ROOT, "LICENSE"), encoding="utf-8") as fh:
            self.assertIn("Copyright (c) 2026 Jake Schincariol", fh.read())

    def test_no_us_leftovers(self):
        for path in text_files():
            rel = os.path.relpath(path, ROOT)
            if rel == "README.md" or rel.startswith("tests" + os.sep):
                continue  # the README compares with the US original; tests assert the words are gone
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            for word in US_ONLY:
                self.assertNotIn(word, text, "%s: %s" % (rel, word))

    def test_no_em_dashes(self):
        for path in text_files():
            with open(path, encoding="utf-8") as fh:
                self.assertNotIn(chr(0x2014), fh.read(), os.path.relpath(path, ROOT))

    def test_every_tool_runs_on_python_3_8(self):
        for s in SKILLS:
            folder = os.path.join(ROOT, s)
            for f in os.listdir(folder):
                if not f.endswith(".py"):
                    continue
                with open(os.path.join(folder, f), encoding="utf-8") as fh:
                    src = fh.read()
                for bad in ("import zoneinfo", "from zoneinfo", ".removeprefix(", ".removesuffix("):
                    self.assertNotIn(bad, src, "%s/%s" % (s, f))
                for rx in (r"(?m)^\s+match \w+.*:$", r"(?<![\w.])(list|dict|tuple)\["):
                    self.assertNotRegex(src, rx, "%s/%s" % (s, f))

    def test_example_config_is_rupees_dry_run_and_intraday(self):
        with open(os.path.join(ROOT, "trader-budget", "config.example.json"), encoding="utf-8") as fh:
            cfg = json.load(fh)
        for k in ("max_loss_per_trade_inr", "max_daily_loss_inr", "max_order_inr", "min_order_inr"):
            self.assertIn(k, cfg, k)
        self.assertFalse([k for k in cfg if k.endswith("_usd")])
        self.assertIs(cfg["paper"], True)
        self.assertIs(cfg["require_stop"], True)
        self.assertIs(cfg["require_news_gate"], True)
        self.assertEqual((cfg["broker"], cfg["exchange"], cfg["product"]), ("kite", "NSE", "MIS"))
        self.assertEqual((cfg["no_entries_before"], cfg["no_entries_after"], cfg["flat_by"]),
                         ("09:30", "15:00", "15:15"))
        for k in ("allow_options", "allow_margin", "allow_short"):
            self.assertIs(cfg[k], False, k)


if __name__ == "__main__":
    unittest.main()
