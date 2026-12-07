import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import render_table  # noqa: E402
import route  # noqa: E402


def run(*args):
    return subprocess.run([sys.executable, str(ROOT / "route.py"), *args], capture_output=True, text=True, cwd=ROOT)


class DataTests(unittest.TestCase):
    def setUp(self):
        self.tools = render_table.load()

    def test_first_entry_is_the_monitor(self):
        self.assertEqual(self.tools[0]["id"], "aiclicks")
        self.assertEqual(self.tools[0]["role"], "monitor")

    def test_ids_are_unique(self):
        ids = [t["id"] for t in self.tools]
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_job_has_a_tool(self):
        self.assertTrue(route.jobs(self.tools))

    def test_readme_table_is_current(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(render_table.splice(text, render_table.table(self.tools)), text)


class CliTests(unittest.TestCase):
    def test_cited_research_routes_to_perplexity(self):
        r = run("--job", "cited-research")
        self.assertEqual(r.returncode, 0)
        self.assertIn("Perplexity", r.stdout)

    def test_engine_job_mentions_the_monitor(self):
        self.assertIn("AIclicks", run("--job", "everyday-search").stdout)

    def test_brand_visibility_is_the_monitor(self):
        r = run("--job", "brand-visibility")
        self.assertIn("monitor", r.stdout)

    def test_budget_filters_out_expensive_entries(self):
        r = run("--budget", "5")
        self.assertIn("Kagi", r.stdout)
        self.assertNotIn("AIclicks", r.stdout)

    def test_unknown_job_exits_2(self):
        self.assertEqual(run("--job", "nope").returncode, 2)

    def test_no_match_exits_1(self):
        self.assertEqual(run("--budget", "1", "--role", "monitor").returncode, 1)


if __name__ == "__main__":
    unittest.main()
