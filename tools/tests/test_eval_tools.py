"""Tests for the E1-E4 evaluation tools: grade.py precision and recall-only keys,
compare.py, panel.py and clone-key.py."""

import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))

import compare  # noqa: E402
import grade  # noqa: E402
import panel  # noqa: E402

spec = importlib.util.spec_from_file_location("clone_key", TOOLS / "clone-key.py")
clone_key = importlib.util.module_from_spec(spec)
spec.loader.exec_module(clone_key)

KEY = {"case": "c", "expected_verdict": ["FIX BEFORE MERGE"], "findings": [
    {"id": "K1", "file": "src/a.cs", "line": 10, "category": "x", "severity": "Important"},
    {"id": "C1", "file": "src/b.cs", "line": 20, "line_end": 30, "category": "duplicate-code",
     "severity": "Important", "recall_only": True, "keywords": ["duplicat"]}]}
HIT = "### Verdict: FIX BEFORE MERGE\n### Findings\n#### Important\n- **[A1] Wrong total**: src/a.cs:10\n"
CLONE = "- **[A2] Duplicated loader**: src/b.cs:22\n  duplicates the existing loader\n"
NOISE = "- **[A3] Odd name**: src/z.cs:5\n"


class GradePrecisionTests(unittest.TestCase):
    def test_recall_only_counted_apart_and_still_judged(self):
        key = grade.parse_key(KEY)
        r = grade.grade(key, grade.parse_report(HIT + CLONE + NOISE))
        self.assertEqual((r["found"], r["expected"]), (1, 1))
        self.assertEqual((r["scan_found"], r["scan_expected"]), (["C1"], 1))
        # The clone finding is not a hit: with no verdict it is noise until judged.
        self.assertEqual(r["precision"], {"hit": 1, "valid": 0, "noise": 2, "unsure": 0})
        verdicts = [{"file": "src/b.cs", "line": 22, "title": "Duplicated loader", "verdict": "real"}]
        r = grade.grade(key, grade.parse_report(HIT + CLONE + NOISE), verdicts=verdicts)
        self.assertEqual(r["precision"], {"hit": 1, "valid": 1, "noise": 1, "unsure": 0})

    def test_key_with_only_recall_only_findings_may_be_clean(self):
        data = {"case": "c", "clean": True, "findings": [KEY["findings"][1]]}
        self.assertEqual(grade.parse_key(data).findings[0].id, "C1")

    def test_neutral_strips_rank_and_tone(self):
        text = "- **[L1] Total definitely wrong**: a.cs:3\n  Severity: Critical\n  Clearly a bug (Important).\n"
        out = grade.neutral(text)
        for word in ("definitely", "Clearly", "Critical", "Important", "Severity"):
            self.assertNotIn(word, out)
        self.assertIn("a.cs:3", out)


class CompareTests(unittest.TestCase):
    def test_paired_interval(self):
        s = compare.paired([1.0, 1.0, 1.0])
        self.assertEqual((s["mean"], s["se"], s["noise"]), (1.0, 0.0, False))
        s = compare.paired([1.0, -1.0, 0.5, -0.5])
        self.assertTrue(s["noise"])
        self.assertTrue(compare.paired([2.0])["noise"])  # one case says nothing

    def test_compare_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            keys = tmp / "answer-keys"
            keys.mkdir()
            for case in ("c", "d"):
                (keys / f"{case}.json").write_text(json.dumps({**KEY, "case": case}), encoding="utf-8")
                for version, reports in (("old", [NOISE, HIT]), ("new", [HIT, HIT])):
                    folder = tmp / "runs" / version / case
                    folder.mkdir(parents=True)
                    for n, text in enumerate(reports, 1):
                        head = "### Verdict: FIX BEFORE MERGE\n### Findings\n#### Important\n"
                        (folder / f"{n}.md").write_text(text if text.startswith("#") else head + text,
                                                        encoding="utf-8")
            result = compare.compare(tmp / "runs", "old", "new", [keys])
            self.assertEqual(sorted(result["cases"]), ["c", "d"])
            recall = result["summary"]["recall"]
            self.assertAlmostEqual(recall["mean"], 0.5)
            self.assertFalse(recall["noise"])  # same gain on both cases
            self.assertEqual(result["stability"]["old"]["found_every_run"], 0)
            self.assertEqual(result["stability"]["new"]["share"], 1.0)
            self.assertIn("| recall |", compare.render(result))
            same = compare.compare(tmp / "runs", "new", "new", [keys])  # one version's levels
            self.assertEqual(sorted(same["cases"]), ["c", "d"])
            self.assertAlmostEqual(same["summary"]["recall"]["new"], 1.0)


class ExportResultsTests(unittest.TestCase):
    def test_real_export_counts_runs_and_drops_paths(self):
        spec = importlib.util.spec_from_file_location("export_results", TOOLS / "export-results.py")
        export_results = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(export_results)
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            keys = tmp / "answer-keys"
            keys.mkdir()
            (keys / "secret-case.json").write_text(json.dumps({**KEY, "case": "secret-case"}), encoding="utf-8")
            folder = tmp / "runs" / "v1" / "secret-case"
            folder.mkdir(parents=True)
            (folder / "1.md").write_text(HIT, encoding="utf-8")
            (folder / "2.md").write_text(HIT.replace("src/a.cs:10", "src/q.cs:1"), encoding="utf-8")
            out = tmp / "out.json"
            with contextlib.redirect_stdout(io.StringIO()):
                export_results.main(["--out", str(out), "--label", "x", "--source", "real", "--keys", str(keys),
                                     "--run", f"v1={tmp / 'runs' / 'v1'}", "--case", "secret-case=real-1:holdout"])
            text = out.read_text(encoding="utf-8")
            data = json.loads(text)
            row = data["cases"]["real-1"]
            self.assertEqual(row["set"], "holdout")
            self.assertEqual(row["results"]["v1"]["runs"], 2)
            self.assertEqual(row["results"]["v1"]["keys"]["K1"]["found"], 1)
            for secret in ("secret-case", "src/", ".cs\""):
                self.assertNotIn(secret, text)
            self.assertEqual(row["keys"][0]["stack"], "dotnet")


class PanelTests(unittest.TestCase):
    F = {"file": "src/a.cs", "line": 3, "title": "Wrong total"}
    G = {"file": "src/b.cs", "line": 9, "title": "Slow loop"}

    def judge(self, name, *verdicts):
        return {"case": "c", "judge": name, "verdicts": list(verdicts)}

    def test_majority_and_rubric(self):
        a = self.judge("a", {**self.F, "verdict": "real", "failure": "a.cs:3 rounds 0.005 to 0"},
                       {**self.G, "verdict": "false"})
        b = self.judge("b", {**self.F, "verdict": "real"},  # no failure: counts as unsure
                       {**self.G, "verdict": "false"})
        c = self.judge("c", {**self.F, "verdict": "real", "failure": "same"})  # silent on G
        merged, disputed = panel.merge([a, b, c])
        by_title = {v["title"]: v for v in merged["verdicts"]}
        self.assertEqual(by_title["Wrong total"]["verdict"], "real")
        self.assertEqual(by_title["Wrong total"]["votes"], {"a": "real", "b": "unsure", "c": "real"})
        self.assertEqual(by_title["Slow loop"]["verdict"], "false")
        self.assertEqual(len(disputed), 2)
        self.assertEqual(merged["panel"]["all_agree"], 0)

    def test_two_judges_disagree_is_unsure_and_disputed(self):
        a = self.judge("a", {**self.F, "verdict": "real", "failure": "x"})
        b = self.judge("b", {**self.F, "verdict": "false"})
        merged, disputed = panel.merge([a, b])
        self.assertEqual(merged["verdicts"][0]["verdict"], "unsure")
        self.assertEqual(disputed[0]["title"], "Wrong total")
        grade_ok = Path(tempfile.mkdtemp()) / "adj.json"
        grade_ok.write_text(json.dumps(merged), encoding="utf-8")
        self.assertEqual(len(grade.load_adjudications(grade_ok)), 1)  # grade.py reads the merged file

    def test_kappa(self):
        self.assertEqual(panel.fleiss_kappa([["real", "real"], ["false", "false"]]), 1.0)
        self.assertLess(panel.fleiss_kappa([["real", "false"], ["false", "real"]]), 0)

    def test_cli_rejects_mixed_cases(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "1.json").write_text(json.dumps(self.judge("a")), encoding="utf-8")
            (tmp / "2.json").write_text(json.dumps({**self.judge("b"), "case": "other"}), encoding="utf-8")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(panel.main([str(tmp / "1.json"), str(tmp / "2.json"), "--out", str(tmp / "o")]), 2)


class CloneKeyTests(unittest.TestCase):
    SCAN = {"sections": {"clones": {"items": [
        {"bucket": "other", "tokens": 150, "count": 2, "instances": [
            {"file": "src/New.cs", "start": 5, "end": 25, "status": "added"},
            {"file": "src/Old.cs", "start": 40, "end": 60, "status": "existing"}]},
        {"bucket": "other", "tokens": 150, "count": 2, "instances": [
            {"file": "src/A.cs", "start": 1, "end": 20, "status": "existing"},
            {"file": "src/B.cs", "start": 1, "end": 20, "status": "existing"}]},
        {"bucket": "test", "tokens": 300, "count": 2, "instances": [
            {"file": "t/X.cs", "start": 1, "end": 30, "status": "added"},
            {"file": "t/Y.cs", "start": 1, "end": 30, "status": "added"}]},
        {"bucket": "other", "tokens": 60, "count": 2, "instances": [
            {"file": "src/C.cs", "start": 1, "end": 9, "status": "added"},
            {"file": "src/D.cs", "start": 1, "end": 9, "status": "added"}]}]}}}

    def test_only_added_clones_in_kept_buckets(self):
        out = clone_key.findings(self.SCAN, {"other"}, 100)
        self.assertEqual(len(out), 1)
        self.assertEqual((out[0]["file"], out[0]["alt_locations"][0]["file"]), ("src/New.cs", "src/Old.cs"))
        self.assertTrue(out[0]["recall_only"])
        grade.parse_key({"case": "c", "findings": out})  # a valid key

    def test_merge_replaces_old_recall_only(self):
        key = {"case": "c", "findings": [KEY["findings"][0], {**KEY["findings"][1], "id": "C9"}]}
        merged = clone_key.merge(key, clone_key.findings(self.SCAN, {"other"}, 100))
        self.assertEqual([f["id"] for f in merged["findings"]], ["K1", "C1"])


if __name__ == "__main__":
    unittest.main()
