#!/usr/bin/env python3
"""Check the format of eval cases and answer keys, without running a model.

For every case folder `skills/<skill>/evals/<case>/` (a folder holding
prompt.md or case.yaml):

- case.yaml, if present, has `schema_version` and a `name` equal to the
  folder name; prompt.md, if present, has a non-empty body or a case.yaml
  that carries the prompt;
- graders/ holds at least one grader file whose frontmatter `type` is a
  known grader type;
- a scaffold script named in case.yaml exists;
- case names are unique across skills;
- `answer-keys/<case>.json` exists and is a valid key (see grade.py) whose
  `case` equals the case name;
- every finding category and trap kind in the keys has a check in
  `coverage/checks.json` (see coverage.py).

Every answer key must also belong to a case. `results/` folders are skipped.

Usage:
    python tools/check-cases.py [repository root]

Exit code 1 on any problem. Standard library only (a small YAML subset is
read by hand: only top-level `key: value` lines and `scaffold_script`).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grade  # noqa: E402
import coverage  # noqa: E402

GRADER_TYPES = {"llm", "regex", "tool_used", "tool_order", "file_exists", "baseline"}
FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|\Z)(.*)\Z", re.S)


def top_level(yaml_text: str) -> dict[str, str]:
    out = {}
    for line in yaml_text.splitlines():
        m = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*?)\s*$", line)
        if m:
            out[m.group(1)] = m.group(2).strip("\"'")
    return out


def check_case(case_dir: Path) -> list[str]:
    errors = []
    name = case_dir.name
    case_yaml = case_dir / "case.yaml"
    prompt_md = case_dir / "prompt.md"
    yaml_text = case_yaml.read_text(encoding="utf-8") if case_yaml.exists() else ""
    fields = top_level(yaml_text)

    if case_yaml.exists():
        if "schema_version" not in fields:
            errors.append(f"{case_yaml}: missing schema_version")
        if fields.get("name") != name:
            errors.append(f"{case_yaml}: name must be {name!r}, found {fields.get('name')!r}")
        m = re.search(r"^\s+scaffold_script\s*:\s*(\S+)", yaml_text, re.M)
        if m and not (case_dir / m.group(1).strip("\"'")).is_file():
            errors.append(f"{case_yaml}: scaffold_script {m.group(1)} not found")

    if prompt_md.exists():
        text = prompt_md.read_text(encoding="utf-8")
        fm = FRONTMATTER_RE.match(text)
        body = fm.group(2) if fm else text
        if not body.strip():
            errors.append(f"{prompt_md}: empty prompt")
    elif not re.search(r"^\s+prompt\s*:", yaml_text, re.M):
        errors.append(f"{case_dir}: no prompt.md and no execution.prompt in case.yaml")

    graders = sorted((case_dir / "graders").glob("*.md")) if (case_dir / "graders").is_dir() else []
    inline_graders = re.search(r"^graders\s*:", yaml_text, re.M)
    if not graders and not inline_graders:
        errors.append(f"{case_dir}: no graders (graders/*.md or graders: in case.yaml)")
    for g in graders:
        fm = FRONTMATTER_RE.match(g.read_text(encoding="utf-8"))
        gtype = top_level(fm.group(1)).get("type") if fm else None
        if gtype not in GRADER_TYPES:
            errors.append(f"{g}: grader type must be one of {sorted(GRADER_TYPES)}, found {gtype!r}")
    return errors


def find_cases(root: Path) -> list[Path]:
    cases = []
    for evals in sorted((root / "skills").glob("*/evals")):
        for d in sorted(p for p in evals.iterdir() if p.is_dir() and p.name != "results"):
            if (d / "prompt.md").exists() or (d / "case.yaml").exists():
                cases.append(d)
    return cases


def main(argv: list[str]) -> int:
    root = Path(argv[0]).resolve() if argv else Path(__file__).resolve().parent.parent
    errors: list[str] = []
    cases = find_cases(root)
    names: dict[str, Path] = {}
    for case in cases:
        if case.name in names:
            errors.append(f"{case}: case name also used by {names[case.name]}")
        names[case.name] = case
        errors.extend(check_case(case))

    keys_dir = root / "answer-keys"
    keys = sorted(keys_dir.glob("*.json")) if keys_dir.is_dir() else []
    for case_name in names:
        key_path = keys_dir / f"{case_name}.json"
        if not key_path.exists():
            errors.append(f"{names[case_name]}: answer key {key_path.relative_to(root)} missing")
    for key_path in keys:
        try:
            key = grade.load_key(key_path)
        except grade.KeyError_ as exc:
            errors.append(str(exc))
            continue
        if key_path.stem not in names:
            errors.append(f"{key_path}: no case folder named {key_path.stem!r}")
        if key.case != key_path.stem:
            errors.append(f"{key_path}: 'case' must be {key_path.stem!r}, found {key.case!r}")

    adj_dir = root / "adjudications"
    adjudications = sorted(adj_dir.glob("*.json")) if adj_dir.is_dir() else []
    for adj_path in adjudications:
        try:
            grade.load_adjudications(adj_path)
        except (grade.KeyError_, ValueError) as exc:
            errors.append(str(exc))
        if adj_path.stem not in names:
            errors.append(f"{adj_path}: no case folder named {adj_path.stem!r}")

    if (root / "coverage" / "checks.json").exists():
        checks, key_data, _, exports = coverage.load(root)
        errors.extend(coverage.problems(checks, key_data, exports))

    for e in errors:
        print(e)
    print(f"{len(cases)} case(s), {len(keys)} key(s), {len(adjudications)} adjudication file(s), {len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
