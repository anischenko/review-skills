"""Tests for tools/check-links.py and tools/check-cases.py."""

import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), TOOLS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


check_links = load("check-links")
check_cases = load("check-cases")


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def quiet(fn, *args):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = fn(*args)
    return code, out.getvalue()


class CheckLinksTests(unittest.TestCase):
    def test_reports_only_broken_relative_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root / "b" / "target.md", "# t\n")
            md = write(
                root / "a.md",
                "[ok](b/target.md) [anchor](b/target.md#t) [ext](https://x.invalid/y.md)\n"
                "[self](#top) ![img](missing.png) [broken](b/nope.md)\n"
                "`[code](nope.md)`\n"
                "```\n[fenced](nope.md)\n```\n",
            )
            errors = check_links.check_file(md)
            self.assertEqual(len(errors), 2, errors)
            self.assertTrue(errors[0].endswith("missing.png"))
            self.assertTrue(errors[1].endswith("b/nope.md"))

    def test_skips_private_folders(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root / "private-evals" / "x.md", "[broken](nope.md)\n")
            write(root / "ok.md", "no links\n")
            self.assertEqual([p.name for p in check_links.markdown_files([root])], ["ok.md"])

    def test_repository_has_no_broken_links(self):
        code, out = quiet(check_links.main, [])
        self.assertEqual(code, 0, out)


class CheckCasesTests(unittest.TestCase):
    def make_case(self, root: Path, name="sample-case", key=True, grader_type="llm"):
        case = root / "skills" / "requesting-logic-review" / "evals" / name
        write(case / "case.yaml", f'schema_version: "1.1"\nname: {name}\ncontext:\n  scaffold_script: place-files.sh\n')
        write(case / "place-files.sh", "#!/usr/bin/env bash\n")
        write(case / "prompt.md", "---\nmax_turns: 40\n---\n\nReview the last commit.\n")
        write(case / "graders" / "01.md", f"---\ntype: {grader_type}\n---\n\nThe verdict is PASS\n")
        if key:
            write(root / "answer-keys" / f"{name}.json", json.dumps({"case": name, "clean": True, "findings": []}))
        return case

    def test_valid_case(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.make_case(Path(tmp))
            code, out = quiet(check_cases.main, [tmp])
            self.assertEqual(code, 0, out)

    def test_problems_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = self.make_case(root, key=False, grader_type="magic")
            (case / "place-files.sh").unlink()
            write(root / "answer-keys" / "orphan.json", json.dumps({"case": "orphan", "findings": []}))
            code, out = quiet(check_cases.main, [tmp])
            self.assertEqual(code, 1)
            for text in ("answer key", "grader type", "scaffold_script", "no case folder"):
                self.assertIn(text, out)

    def test_name_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = self.make_case(Path(tmp))
            write(case / "case.yaml", 'schema_version: "1.1"\nname: other\n')
            code, out = quiet(check_cases.main, [tmp])
            self.assertEqual(code, 1)
            self.assertIn("name must be", out)

    def test_repository_cases_are_valid(self):
        code, out = quiet(check_cases.main, [])
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
