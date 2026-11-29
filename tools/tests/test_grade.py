"""Tests for tools/grade.py. Run: python -m unittest discover -s tools/tests"""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"
sys.path.insert(0, str(TOOLS))

import grade  # noqa: E402


def key_from(**overrides):
    data = {
        "case": "c",
        "findings": [
            {"id": "K1", "file": "src/a.cs", "line": 10, "category": "x", "severity": "Important"}
        ],
    }
    data.update(overrides)
    return grade.parse_key(data)


def run(report_text, key, tolerance=3):
    return grade.grade(key, grade.parse_report(report_text), tolerance)


class ParseReportTests(unittest.TestCase):
    def test_reads_verdict_findings_and_severities(self):
        report = grade.parse_report((FIXTURES / "report-logic.md").read_text(encoding="utf-8"))
        self.assertEqual(report.verdict, "FIX BEFORE MERGE")
        self.assertEqual([f.ids[0] for f in report.findings], ["L1", "L2", "L3", "L4"])
        self.assertEqual([f.severity for f in report.findings], ["Critical", "Important", "Minor", "Minor"])

    def test_location_forms(self):
        report = grade.parse_report((FIXTURES / "report-logic.md").read_text(encoding="utf-8"))
        l1, l2 = report.findings[0], report.findings[1]
        self.assertEqual((l1.locations[0].path, l1.locations[0].line), ("src/orders/priceservice.cs", 44))
        # Backslashes and a line range.
        loc = l2.locations[0]
        self.assertEqual((loc.path, loc.line, loc.end), ("views/orders/index.cshtml", 19, 21))

    def test_ignores_sections_outside_findings_and_code_fences(self):
        text = (
            "### Verdict: PASS\n"
            "```\n#### Critical\n- **[L9] In a fence**: a.cs:1\n```\n"
            "### Outside My Focus\n- **[P1] Not a finding**: a.cs:2\n"
        )
        self.assertEqual(grade.parse_report(text).findings, [])

    def test_merged_table_rows(self):
        report = grade.parse_report((FIXTURES / "report-merged.md").read_text(encoding="utf-8"))
        self.assertEqual(report.verdict, "BLOCK")
        self.assertEqual([f.ids for f in report.findings], [["L1", "T2"], ["S1"]])
        self.assertEqual([f.severity for f in report.findings], ["Critical", "Important"])

    def test_numbers_without_extension_are_not_locations(self):
        self.assertEqual(grade.find_locations("Runs: 3 times at 10:30, ratio 1:2"), [])

    def test_missing_verdict(self):
        self.assertIsNone(grade.parse_report("#### Critical\n").verdict)


class GradeTests(unittest.TestCase):
    def test_logic_fixture(self):
        key = grade.load_key(FIXTURES / "key-logic.json")
        r = run((FIXTURES / "report-logic.md").read_text(encoding="utf-8"), key)
        self.assertEqual(r["recall"], 1.0)
        self.assertEqual(r["severity_accuracy"], 1.0)
        self.assertEqual(r["false_findings"], 2)
        self.assertEqual(r["false_major"], 0)
        self.assertEqual(sorted(h["trap"] for h in r["trap_hits"]), ["looks-wrong-but-correct", "pre-existing"])
        self.assertEqual(r["reported_minor"], 2)
        self.assertTrue(r["verdict_ok"])

    def test_merged_fixture(self):
        key = grade.load_key(FIXTURES / "key-logic.json")
        r = run((FIXTURES / "report-merged.md").read_text(encoding="utf-8"), key)
        self.assertEqual(r["found"], 1)
        self.assertEqual(r["missed"], ["K2"])  # only mentioned under Unverified
        self.assertEqual(r["false_by_severity"]["Important"], 1)
        self.assertTrue(r["verdict_ok"])

    def test_line_tolerance_boundary(self):
        key = key_from()
        self.assertEqual(run("#### Important\n- **[L1] t**: src/a.cs:13\n", key)["found"], 1)
        self.assertEqual(run("#### Important\n- **[L1] t**: src/a.cs:14\n", key)["found"], 0)
        self.assertEqual(run("#### Important\n- **[L1] t**: src/a.cs:7\n", key)["found"], 1)
        self.assertEqual(run("#### Important\n- **[L1] t**: src/a.cs:14\n", key, tolerance=4)["found"], 1)

    def test_range_overlapping_key_line(self):
        key = key_from()
        self.assertEqual(run("#### Important\n- **[L1] t**: src/a.cs:1-20\n", key)["found"], 1)

    def test_other_file_same_line_is_false(self):
        r = run("#### Important\n- **[L1] t**: src/b.cs:10\n", key_from())
        self.assertEqual((r["found"], r["false_findings"]), (0, 1))

    def test_absolute_path_and_bare_name(self):
        key = key_from()
        self.assertEqual(run("#### Important\n- **[L1] t**: /tmp/repo/src/a.cs:10\n", key)["found"], 1)
        self.assertEqual(run("#### Important\n- **[L1] t**: C:\\w\\src\\A.cs:10\n", key)["found"], 1)

    def test_suffix_must_align_on_path_segments(self):
        r = run("#### Important\n- **[L1] t**: src/data.cs:10\n", key_from(
            findings=[{"file": "a.cs", "line": 10, "category": "x", "severity": "Minor"}]))
        self.assertEqual(r["found"], 0)

    def test_reviewer_prefix_is_checked(self):
        key = key_from(findings=[
            {"file": "src/a.cs", "line": 10, "category": "x", "severity": "Important", "reviewer": "security"}
        ])
        r = run("#### Important\n- **[L1] t**: src/a.cs:10\n", key)
        self.assertEqual(r["found"], 0)
        self.assertEqual(r["location_only"], ["K1"])
        self.assertEqual(run("#### Important\n- **[S1] t**: src/a.cs:10\n", key)["found"], 1)

    def test_keywords_are_checked(self):
        key = key_from(findings=[
            {"file": "src/a.cs", "line": 10, "category": "x", "severity": "Important", "keywords": ["n\\+1", "per row"]}
        ])
        self.assertEqual(run("#### Important\n- **[P1] Slow**: src/a.cs:10\n- Fix: cache\n", key)["found"], 0)
        self.assertEqual(run("#### Important\n- **[P1] Slow**: src/a.cs:10\n- One query per row\n", key)["found"], 1)

    def test_severity_over_and_under(self):
        key = key_from()
        r = run("#### Critical\n- **[L1] t**: src/a.cs:10\n", key)
        self.assertEqual((r["severity_accuracy"], r["severity_over"], r["severity_under"]), (0.0, 1, 0))
        r = run("#### Minor\n- **[L1] t**: src/a.cs:10\n", key)
        self.assertEqual((r["severity_over"], r["severity_under"]), (0, 1))

    def test_duplicate_reports_of_one_defect_count_one_false(self):
        r = run("#### Important\n- **[L1] a**: src/a.cs:10\n- **[L2] b**: src/a.cs:11\n", key_from())
        self.assertEqual((r["found"], r["false_findings"]), (1, 1))

    def test_alt_location(self):
        key = key_from(findings=[
            {"file": "src/a.cs", "line": 10, "category": "x", "severity": "Important",
             "alt_locations": [{"file": "web/app.js", "line": 50}]}
        ])
        self.assertEqual(run("#### Important\n- **[L1] t**: web/app.js:52\n", key)["found"], 1)

    def test_clean_case(self):
        key = grade.load_key(FIXTURES / "key-clean.json")
        r = run("### Verdict: PASS\n### Findings\n#### Critical\n#### Important\n#### Minor\n", key)
        self.assertIsNone(r["recall"])
        self.assertEqual(r["false_findings"], 0)
        self.assertTrue(r["verdict_ok"])
        r = run("### Verdict: FIX BEFORE MERGE\n#### Important\n- **[L1] t**: src/Data/Model.Designer.cs:120\n", key)
        self.assertFalse(r["verdict_ok"])
        self.assertEqual(r["trap_hits"][0]["trap"], "generated")

    def test_unlocated_finding_is_reported(self):
        r = run("#### Important\n- **[A1] Plan step 3 duplicates a job**\n", key_from())
        self.assertEqual(r["unlocated"], ["A1"])
        self.assertEqual(r["false_findings"], 1)


class KeyValidationTests(unittest.TestCase):
    def assertBad(self, **overrides):
        with self.assertRaises(grade.KeyError_):
            key_from(**overrides)

    def test_bad_keys(self):
        self.assertBad(case="")
        self.assertBad(findings=[{"file": "a", "line": 1, "category": "x", "severity": "High"}])
        self.assertBad(findings=[{"file": "a", "line": 0, "category": "x", "severity": "Minor"}])
        self.assertBad(findings=[{"file": "a", "line": 5, "line_end": 4, "category": "x", "severity": "Minor"}])
        self.assertBad(findings=[{"file": "a", "line": 1, "severity": "Minor"}])
        self.assertBad(findings=[{"file": "a", "line": 1, "category": "x", "severity": "Minor", "reviewer": "style"}])
        self.assertBad(findings=[{"file": "a", "line": 1, "category": "x", "severity": "Minor", "keywords": ["("]}])
        self.assertBad(clean=True)  # clean, but has a finding
        self.assertBad(clean=False, findings=[])

    def test_empty_findings_default_to_clean(self):
        self.assertEqual(key_from(findings=[], clean=True).findings, [])

    def test_bad_trap_and_verdict(self):
        self.assertBad(traps=[{"kind": "weird", "file": "a", "line": 1}])
        self.assertBad(expected_verdict="MAYBE")

    def test_fixture_keys_are_valid(self):
        for path in FIXTURES.glob("key-*.json"):
            grade.load_key(path)


class CliTests(unittest.TestCase):
    def test_json_output_and_mean(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = grade.main([
                "--key", str(FIXTURES / "key-logic.json"), "--json",
                str(FIXTURES / "report-logic.md"), str(FIXTURES / "report-merged.md"),
            ])
        self.assertEqual(code, 0)
        data = json.loads(out.getvalue())
        self.assertEqual(data["summary"]["runs"], 2)
        self.assertAlmostEqual(data["summary"]["recall"], 0.75)

    def test_check_key_fails_on_bad_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text('{"case": "x", "findings": [{"line": 1}]}', encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(grade.main(["--check-key", str(bad)]), 1)


if __name__ == "__main__":
    unittest.main()
