#!/usr/bin/env python3
"""Compare two versions of the skills over several runs per case (E1, E2).

Reports are laid out as `<runs>/<version>/<case>/<n>.md` (any file names; each
file is one run). Every report is graded with tools/grade.py against its
answer key and adjudications.

For each metric the script averages the runs of a case, takes the paired
difference new - old per case, and reports the mean difference with a 95%
confidence interval whose standard error is clustered by case (the cases, not
the runs, are the independent units). A difference whose interval contains 0
is reported as noise.

Metrics per run: recall (keyed findings found / expected), hits, valid
(not in the key, judged real), noise (judged false or not judged yet),
major noise (Critical + Important), trap hits, verdict correct, scan recall
(recall-only keys). Stability: of the keyed findings a version found at least
once, the share it found in every run.

Usage:
    python tools/compare.py --runs runs/round --old OLD --new NEW
        [--keys answer-keys] [--keys private-evals/answer-keys]
        [--adjudications DIR] [--case NAME ...] [--json]

Standard library only.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grade  # noqa: E402

# Two-sided 95% critical values of Student's t for 1..30 degrees of freedom.
T95 = [12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228, 2.201, 2.179, 2.160, 2.145,
       2.131, 2.120, 2.110, 2.101, 2.093, 2.086, 2.080, 2.074, 2.069, 2.064, 2.060, 2.056, 2.052, 2.048,
       2.045, 2.042]
METRICS = [  # name, unit, better when higher
    ("recall", "pp", True), ("hit", "per case", True), ("valid", "per case", True),
    ("noise", "per case", False), ("noise_major", "per case", False), ("trap_hits", "per case", False),
    ("verdict_ok", "pp", True), ("scan_recall", "pp", True),
]


def run_metrics(r: dict) -> dict:
    return {
        "recall": r["recall"],
        "hit": r["precision"]["hit"],
        "valid": r["precision"]["valid"],
        "noise": r["precision"]["noise"],
        "noise_major": r["false_major"],
        "trap_hits": len(r["trap_hits"]),
        "verdict_ok": None if r["verdict_ok"] is None else float(r["verdict_ok"]),
        "scan_recall": len(r["scan_found"]) / r["scan_expected"] if r["scan_expected"] else None,
    }


def mean(values: list) -> float | None:
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def paired(diffs: list[float]) -> dict:
    """Mean of per-case differences, standard error clustered by case, 95% interval."""
    n = len(diffs)
    if n == 0:
        return {"n": 0, "mean": None, "se": None, "low": None, "high": None, "noise": True}
    m = sum(diffs) / n
    if n == 1:
        return {"n": 1, "mean": m, "se": None, "low": None, "high": None, "noise": True}
    se = math.sqrt(sum((d - m) ** 2 for d in diffs) / (n - 1) / n)
    t = T95[n - 2] if n - 1 <= len(T95) else 1.96
    low, high = m - t * se, m + t * se
    return {"n": n, "mean": m, "se": se, "low": low, "high": high, "noise": low <= 0 <= high}


def find_key(case: str, key_dirs: list[Path]) -> Path | None:
    return next((d / f"{case}.json" for d in key_dirs if (d / f"{case}.json").exists()), None)


def grade_case(case_dir: Path, key_path: Path, adj_dir: Path | None) -> list[dict]:
    key = grade.load_key(key_path)
    adj = (adj_dir or key_path.resolve().parent.parent / "adjudications") / f"{key.case}.json"
    verdicts = grade.load_adjudications(adj) if adj.exists() else []
    return [grade.grade(key, grade.parse_report(p.read_text(encoding="utf-8")), grade.DEFAULT_TOLERANCE, verdicts)
            for p in sorted(case_dir.glob("*.md"))]


def stability(results: list[dict]) -> tuple[int, int]:
    """(keyed findings found in every run, keyed findings found in at least one run)."""
    if not results:
        return 0, 0
    found = [{row["key"] for row in r["matched"]} for r in results]
    return len(set.intersection(*found)), len(set.union(*found))


def compare(runs: Path, old: str, new: str, key_dirs: list[Path], adj_dir: Path | None = None,
            only: list[str] | None = None) -> dict:
    cases = sorted({p.name for p in (runs / old).iterdir() if p.is_dir()}
                   & {p.name for p in (runs / new).iterdir() if p.is_dir()})
    if only:
        cases = [c for c in cases if c in only]
    per_case, skipped = {}, []
    stab = {old: [0, 0], new: [0, 0]}
    for case in cases:
        key_path = find_key(case, key_dirs)
        if key_path is None:
            skipped.append(case)
            continue
        row = {}
        for version in (old, new):
            results = grade_case(runs / version / case, key_path, adj_dir)
            if not results:
                break
            all_runs, any_run = stability(results)
            stab[version][0] += all_runs
            stab[version][1] += any_run
            metrics = [run_metrics(r) for r in results]
            row[version] = {"runs": len(results), **{m: mean([x[m] for x in metrics]) for m, _, _ in METRICS}}
        if len(row) == len({old, new}):  # old == new measures one version's levels
            per_case[case] = row
        else:
            skipped.append(case)

    summary = {}
    for m, unit, higher in METRICS:
        both = [c for c, row in per_case.items() if row[old][m] is not None and row[new][m] is not None]
        diffs = [per_case[c][new][m] - per_case[c][old][m] for c in both]
        stats = paired(diffs)
        stats.update(unit=unit, higher_is_better=higher,
                     old=mean([per_case[c][old][m] for c in both]), new=mean([per_case[c][new][m] for c in both]))
        summary[m] = stats
    return {"old": old, "new": new, "cases": per_case, "skipped": skipped, "summary": summary,
            "stability": {v: {"found_every_run": a, "found_any_run": b, "share": (a / b) if b else None}
                          for v, (a, b) in stab.items()}}


def fmt(value: float | None, unit: str) -> str:
    if value is None:
        return "n/a"
    return f"{value * 100:+.0f}" if unit == "pp" else f"{value:+.2f}"


def level(value: float | None, unit: str) -> str:
    if value is None:
        return "n/a"
    return f"{value:.0%}" if unit == "pp" else f"{value:.2f}"


def render(result: dict) -> str:
    old, new = result["old"], result["new"]
    runs = sorted({row[v]["runs"] for row in result["cases"].values() for v in (old, new)})
    lines = [f"# {old} → {new}", "",
             f"{len(result['cases'])} cases, runs per case and version: {', '.join(map(str, runs)) or 'none'}."
             " Differences are new − old per case, averaged over cases; 95% interval with the error clustered"
             " by case. *noise* = the interval contains 0.", "",
             "| Metric | Unit | Old | New | Difference | 95% interval | Cases | Reading |",
             "|---|---|---|---|---|---|---|---|"]
    for m, s in result["summary"].items():
        if not s["n"]:
            continue
        interval = "n/a" if s["low"] is None else f"{fmt(s['low'], s['unit'])} … {fmt(s['high'], s['unit'])}"
        if s["noise"]:
            reading = "noise"
        else:
            reading = "better" if (s["mean"] > 0) == s["higher_is_better"] else "worse"
        unit = "percentage points" if s["unit"] == "pp" else s["unit"]
        lines.append(f"| {m} | {unit} | {level(s['old'], s['unit'])} | {level(s['new'], s['unit'])} |"
                     f" {fmt(s['mean'], s['unit'])} | {interval} | {s['n']} | {reading} |")
    lines += ["", "Stability (keyed findings found in every run / found in any run): "
              + "; ".join(f"{v} {s['found_every_run']}/{s['found_any_run']}"
                          + (f" ({s['share']:.0%})" if s["share"] is not None else "")
                          for v, s in result["stability"].items()) + "."]
    changed = [(c, row) for c, row in result["cases"].items()
               if any((row[new][m] or 0) != (row[old][m] or 0) for m in ("recall", "noise", "trap_hits", "verdict_ok"))]
    if changed:
        lines += ["", "| Case | Recall old → new | Noise old → new | Trap hits old → new | Verdict ok old → new |",
                  "|---|---|---|---|---|"]
        for c, row in changed:
            cells = [f"{level(row[old][m], u)} → {level(row[new][m], u)}"
                     for m, u in (("recall", "pp"), ("noise", ""), ("trap_hits", ""), ("verdict_ok", "pp"))]
            lines.append(f"| {c} | " + " | ".join(cells) + " |")
    if result["skipped"]:
        lines += ["", "Skipped (no key or no reports): " + ", ".join(result["skipped"]) + "."]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--runs", type=Path, required=True, help="folder holding <version>/<case>/<n>.md")
    parser.add_argument("--old", required=True)
    parser.add_argument("--new", required=True)
    parser.add_argument("--keys", type=Path, action="append", help="answer-key folder (repeatable)")
    parser.add_argument("--adjudications", type=Path, help="adjudication folder (default: next to each key folder)")
    parser.add_argument("--case", action="append", help="only these cases (repeatable)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    key_dirs = args.keys or [Path(__file__).resolve().parent.parent / "answer-keys"]
    try:
        result = compare(args.runs, args.old, args.new, key_dirs, args.adjudications, args.case)
    except (OSError, grade.KeyError_, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(result, indent=1) if args.json else render(result), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
