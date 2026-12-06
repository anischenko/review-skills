#!/usr/bin/env python3
"""Export graded runs as per-key results that tools/coverage.py reads.

Grades every report of the given runs against its answer key (tools/grade.py)
and writes, per case and version: runs, verdicts right, how many runs found
each keyed finding and at which severity, trap hits by kind, and the
precision counts. With --source real the export keeps no file paths, titles
or case names: only categories, severities, trap kinds and the stack (from
the file extension), so results on private code can be published.

Usage:
    python tools/export-results.py --out FILE --label TEXT --source real|synthetic
        --keys DIR [--keys DIR] [--adjudications DIR]
        --run VERSION=DIR [--run VERSION=DIR]
        --case CASE[=PUBLIC_ID][:SET] [--case ...]

A run DIR holds <case>/<n>.md (several runs) or <case>.md (one run).
SET is a free label such as tuning or holdout.
Standard library only.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grade  # noqa: E402
from coverage import SKILL_REVIEWER, stack_of  # noqa: E402


def reports(run_dir: Path, case: str) -> list[Path]:
    folder = run_dir / case
    if folder.is_dir():
        return sorted(folder.glob("*.md"), key=lambda p: (len(p.stem), p.stem))
    single = run_dir / f"{case}.md"
    return [single] if single.exists() else []


def find_key(case: str, key_dirs: list[Path]) -> Path:
    for d in key_dirs:
        p = d / f"{case}.json"
        if p.exists():
            return p
    raise SystemExit(f"no answer key for {case}")


def export_case(case: str, key_dirs: list[Path], adj_dir: Path | None, runs: dict[str, Path], real: bool) -> dict:
    key_path = find_key(case, key_dirs)
    raw = json.loads(key_path.read_text(encoding="utf-8"))
    key = grade.load_key(key_path)
    adj = (adj_dir or key_path.parent.parent / "adjudications") / f"{case}.json"
    verdicts = grade.load_adjudications(adj) if adj.exists() else []
    keyed = [kf for kf in key.findings if not kf.recall_only]
    out = {
        "reviewer": SKILL_REVIEWER.get(raw.get("skill"), "all"),
        "clean": bool(raw.get("clean")),
        "keys": [{"id": kf.id, "category": kf.category, "severity": kf.severity,
                  "stack": stack_of(kf.locations[0].path) if kf.locations else None} for kf in keyed],
        "traps": [{"kind": t.kind, "stack": stack_of(t.location.path)} for t in key.traps],
        "results": {},
    }
    if not real:
        for row, kf in zip(out["keys"], keyed):
            row["file"] = kf.locations[0].path if kf.locations else ""
    for version, run_dir in runs.items():
        files = reports(run_dir, case)
        if not files:
            continue
        graded = [grade.grade(key, grade.parse_report(p.read_text(encoding="utf-8")), grade.DEFAULT_TOLERANCE,
                              verdicts) for p in files]
        per_key = {kf.id: {"found": 0, "exact": 0, "over": 0, "under": 0} for kf in keyed}
        for g in graded:
            for m in g["matched"]:
                d = grade.SEVERITY_RANK[m["reported"]] - grade.SEVERITY_RANK[m["expected"]]
                row = per_key[m["key"]]
                row["found"] += 1
                row["exact" if d == 0 else "over" if d > 0 else "under"] += 1
        out["results"][version] = {
            "runs": len(graded),
            "verdict_ok": sum(1 for g in graded if g["verdict_ok"]),
            "keys": per_key,
            "trap_hits": dict(Counter(h["trap"] for g in graded for h in g["trap_hits"])),
            "valid": sum(g["precision"]["valid"] for g in graded),
            "noise": sum(g["precision"]["noise"] for g in graded),
            "noise_major": sum(g["false_major"] for g in graded),
            "unsure": sum(g["precision"]["unsure"] for g in graded),
            "unadjudicated": sum(g["unadjudicated"] for g in graded),
        }
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--label", required=True, help="what was run, in one sentence")
    p.add_argument("--source", choices=["real", "synthetic"], required=True)
    p.add_argument("--keys", type=Path, action="append", required=True)
    p.add_argument("--adjudications", type=Path)
    p.add_argument("--run", action="append", required=True, metavar="VERSION=DIR")
    p.add_argument("--case", action="append", required=True, metavar="CASE[=PUBLIC_ID][:SET]")
    a = p.parse_args(argv)
    runs = dict(r.split("=", 1) for r in a.run)
    runs = {v: Path(d) for v, d in runs.items()}
    real = a.source == "real"
    cases = {}
    for spec in a.case:
        spec, _, set_ = spec.partition(":")
        case, _, public = spec.partition("=")
        if real and not public:
            raise SystemExit(f"--source real needs a public id for {case} (CASE=PUBLIC_ID)")
        row = export_case(case, a.keys, a.adjudications, runs, real)
        if set_:
            row["set"] = set_
        cases[public or case] = row
    data = {"label": a.label, "source": a.source, "versions": list(runs), "cases": cases}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"{a.out}: {len(cases)} case(s), versions {', '.join(runs)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
