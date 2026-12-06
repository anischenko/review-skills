"""Tests for tools/coverage.py."""

import importlib.util
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("coverage_tool", TOOLS / "coverage.py")
coverage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(coverage)

CHECKS = {
    "stacks": ["dotnet", "js", "ts", "react"],
    "checks": [
        {"id": "a.n1", "reviewer": "performance", "what": "N+1", "source": "s", "categories": ["n-plus-one"],
         "stacks": {"generic": "method", "dotnet": "notes"}},
        {"id": "a.scope", "reviewer": "all", "what": "scope", "source": "s", "trap_kinds": ["pre-existing"],
         "stacks": {"generic": "method"}},
        {"id": "a.later", "reviewer": "all", "what": "later", "source": "s", "planned": True, "stacks": {}},
    ],
}
KEYS = [
    {"case": "c1", "skill": "requesting-performance-review", "findings": [
        {"id": "K1", "file": "src/Job.cs", "category": "n-plus-one"},
        {"id": "K2", "file": "src/app.js", "category": "n-plus-one"}],
     "traps": [{"kind": "pre-existing", "file": "src/Old.cs"}]},
    {"case": "c2", "skill": "requesting-performance-review", "clean": True, "findings": [], "traps": []},
]
RESULTS = {"run": "r", "versions": {"old": "o", "new": "n"}, "cases": {
    "c1": {"old": {"missed": ["K2"], "trap_kinds": ["pre-existing"]},
           "new": {"missed": [], "trap_kinds": []}}}}


class CoverageTest(unittest.TestCase):
    def test_measure_counts_found_and_stacks(self):
        m = coverage.measure(CHECKS["checks"][0], KEYS, RESULTS)
        self.assertEqual(m["cases"], {"c1"})
        self.assertEqual(m["found"], {"old": 1, "new": 2})
        self.assertEqual(m["expected"], 2)
        self.assertEqual(set(m["by_stack"]), {"dotnet", "js"})

    def test_trap_hits_counted_by_kind(self):
        m = coverage.measure(CHECKS["checks"][1], KEYS, RESULTS)
        self.assertEqual(m["trap_hits"], {"old": 1, "new": 0})

    def test_reliability_labels(self):
        self.assertEqual(coverage.reliability(CHECKS["checks"][0], {"cases": {"c1"}}), "one case")
        self.assertEqual(coverage.reliability(CHECKS["checks"][0], {"cases": {"c1", "c2"}}), "measured")
        self.assertEqual(coverage.reliability(CHECKS["checks"][2], {"cases": set()}), "planned")

    def test_stack_cells(self):
        m = coverage.measure(CHECKS["checks"][0], KEYS, RESULTS)
        self.assertEqual(coverage.stack_cell(CHECKS["checks"][0], "dotnet", m), "notes · 1")
        self.assertEqual(coverage.stack_cell(CHECKS["checks"][0], "ts", m), "method, untested stack")
        self.assertEqual(coverage.stack_cell(CHECKS["checks"][2], "dotnet", m), "planned")

    def test_unmapped_category_is_a_problem(self):
        keys = KEYS + [{"case": "c3", "findings": [{"id": "K1", "file": "a.cs", "category": "new-thing"}],
                        "traps": [{"kind": "odd", "file": "a.cs"}]}]
        errors = coverage.problems(CHECKS, keys)
        self.assertTrue(any("new-thing" in e for e in errors))
        self.assertTrue(any("'odd'" in e for e in errors))

    def test_duplicate_id_is_a_problem(self):
        checks = {"stacks": [], "checks": CHECKS["checks"] + [CHECKS["checks"][0]]}
        self.assertTrue(any("duplicate id a.n1" in e for e in coverage.problems(checks, [])))

    def test_real_export_counted_apart_from_synthetic(self):
        export = {"label": "x.", "source": "real", "versions": ["o"], "cases": {"real-1": {
            "reviewer": "performance", "clean": False,
            "keys": [{"id": "K1", "category": "n-plus-one", "severity": "Important", "stack": "dotnet"}],
            "traps": [{"kind": "pre-existing", "stack": "dotnet"}],
            "results": {"o": {"runs": 3, "verdict_ok": 3, "keys": {"K1": {"found": 1, "exact": 0, "over": 1,
                                                                          "under": 0}},
                              "trap_hits": {"pre-existing": 2}, "valid": 0, "noise": 0, "noise_major": 0,
                              "unsure": 0, "unadjudicated": 0}}}}}
        m = coverage.measure_export(CHECKS["checks"][0], export)
        self.assertEqual(m["cases"], {"real-1"})
        self.assertEqual(m["versions"]["o"]["found"], 1)
        self.assertEqual(m["versions"]["o"]["expected"], 3)
        self.assertEqual(coverage.export_text(m), "o: found 1/3 runs (1 too high)")
        traps = coverage.measure_export(CHECKS["checks"][1], export)
        self.assertEqual(coverage.export_text(traps), "o: trap hits 2 in 3 runs")
        text = coverage.render(CHECKS, KEYS, RESULTS, [export])
        self.assertIn("| 1: o: found 1/3 runs (1 too high) |", text)
        self.assertNotIn("Synthetic overstates real", text)  # synthetic 3/4 is under the 80% bar
        self.assertIn("notes · 1 + 1 real", text)

    def test_export_category_without_check_is_a_problem(self):
        export = {"source": "real", "cases": {"real-1": {"keys": [{"id": "K1", "category": "odd-cat"}]}}}
        self.assertTrue(any("odd-cat" in e for e in coverage.problems(CHECKS, [], [export])))

    def test_repository_coverage_is_current(self):
        self.assertEqual(coverage.main(["--check", str(TOOLS.parent)]), 0)


if __name__ == "__main__":
    unittest.main()
