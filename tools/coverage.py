#!/usr/bin/env python3
"""Build COVERAGE.md: what each check does, where it is written, how well it is measured.

Inputs:
- coverage/checks.json: one entry per check (see its "about" field);
- answer-keys/*.json: which cases measure which check (finding categories,
  trap kinds) and on which stack (file extensions);
- benchmarks/results/*.json: per-key results of the latest graded full run
  on the synthetic cases (written by the run's grading script); the last
  file by name is used;
- benchmarks/results/graded/*.json: per-key results of other graded runs,
  written by tools/export-results.py: partial re-runs of synthetic cases and
  runs on real commits ("source": "real", anonymised: categories, severities,
  trap kinds and stacks only).

Usage:
    python tools/coverage.py [--check] [repository root]

--check: exit 1 if COVERAGE.md is out of date or a key category has no check.
Standard library only.
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

EXT_STACK = {
    ".cs": "dotnet", ".cshtml": "dotnet", ".csproj": "dotnet", ".config": "dotnet", ".sql": "dotnet",
    ".vbhtml": "dotnet", ".razor": "blazor", ".js": "js", ".mjs": "js", ".cjs": "js",
    ".ts": "ts", ".tsx": "react", ".jsx": "react",
}
SKILL_REVIEWER = {
    "requesting-logic-review": "logic", "requesting-performance-review": "performance",
    "requesting-security-review": "security", "requesting-test-review": "test",
    "requesting-architecture-review": "architecture",
}
REVIEWERS = ["all", "logic", "performance", "security", "test", "architecture"]


def stack_of(path: str) -> str | None:
    return EXT_STACK.get(Path(path).suffix.lower())


def load(root: Path):
    checks = json.loads((root / "coverage" / "checks.json").read_text(encoding="utf-8"))
    keys = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((root / "answer-keys").glob("*.json"))]
    results_files = sorted((root / "benchmarks" / "results").glob("*.json"))
    results = json.loads(results_files[-1].read_text(encoding="utf-8")) if results_files else None
    exports = [json.loads(p.read_text(encoding="utf-8"))
               for p in sorted((root / "benchmarks" / "results" / "graded").glob("*.json"))]
    return checks, keys, results, exports


def problems(checks: dict, keys: list[dict], exports: list[dict] = ()) -> list[str]:
    out = []
    ids = [c["id"] for c in checks["checks"]]
    for i in sorted({i for i in ids if ids.count(i) > 1}):
        out.append(f"coverage/checks.json: duplicate id {i}")
    for c in checks["checks"]:
        if c["reviewer"] not in REVIEWERS:
            out.append(f"coverage/checks.json: {c['id']}: unknown reviewer {c['reviewer']!r}")
        for s in c.get("stacks", {}):
            if s != "generic" and s not in checks["stacks"]:
                out.append(f"coverage/checks.json: {c['id']}: unknown stack {s!r}")
    mapped = {cat for c in checks["checks"] for cat in c.get("categories", [])}
    mapped_traps = {k for c in checks["checks"] for k in c.get("trap_kinds", [])}
    for k in keys:
        for f in k.get("findings", []):
            if f.get("category") not in mapped and not f.get("recall_only"):
                out.append(f"answer-keys/{k['case']}.json: category {f.get('category')!r} has no check in coverage/checks.json")
        for t in k.get("traps", []):
            if t.get("kind") not in mapped_traps:
                out.append(f"answer-keys/{k['case']}.json: trap kind {t.get('kind')!r} has no check in coverage/checks.json")
    for e in exports:
        for name, case in e["cases"].items():
            for f in case["keys"]:
                if f["category"] not in mapped:
                    out.append(f"benchmarks/results/graded: {name}: category {f['category']!r} has no check in coverage/checks.json")
    return out


def measure_export(check: dict, export: dict) -> dict:
    """Cases of one export that measure the check, and per version how many key-runs found it."""
    cats, kinds = set(check.get("categories", [])), set(check.get("trap_kinds", []))
    cases, by_stack = set(), defaultdict(set)
    per_version: dict[str, dict] = {}
    for name, case in export["cases"].items():
        keys = [k for k in case["keys"] if k["category"] in cats]
        traps = [t for t in case["traps"] if t["kind"] in kinds]
        if not keys and not traps:
            continue
        cases.add(name)
        for x in keys + traps:
            if x.get("stack"):
                by_stack[x["stack"]].add(name)
        for version, r in case["results"].items():
            v = per_version.setdefault(version, {"found": 0, "expected": 0, "over": 0, "under": 0,
                                                 "trap_hits": 0, "trap_runs": 0})
            for k in keys:
                row = r["keys"][k["id"]]
                v["expected"] += r["runs"]
                v["found"] += row["found"]
                v["over"] += row["over"]
                v["under"] += row["under"]
            if traps:
                v["trap_runs"] += r["runs"]
                v["trap_hits"] += sum(n for kind, n in r["trap_hits"].items() if kind in kinds)
    return {"cases": cases, "by_stack": by_stack, "versions": per_version}


def plural(n: int, word: str) -> str:
    return word if n == 1 else word + "s"


def export_text(m: dict) -> str:
    parts = []
    for version, v in m["versions"].items():
        bits = []
        if v["expected"]:
            sev = ", ".join(x for x in (f"{v['over']} too high" if v["over"] else "",
                                         f"{v['under']} too low" if v["under"] else "") if x)
            bits.append(f"found {v['found']}/{v['expected']} {plural(v['expected'], 'run')}" + (f" ({sev})" if sev else ""))
        if v["trap_runs"]:
            bits.append(f"trap hits {v['trap_hits']} in {v['trap_runs']} {plural(v['trap_runs'], 'run')}")
        if bits:
            parts.append(f"{version}: " + ", ".join(bits))
    return "; ".join(parts)


def found_rate(m: dict) -> tuple[int, int]:
    found = sum(v["found"] for v in m["versions"].values())
    expected = sum(v["expected"] for v in m["versions"].values())
    return found, expected


def measure(check: dict, keys: list[dict], results: dict | None) -> dict:
    cats, kinds = set(check.get("categories", [])), set(check.get("trap_kinds", []))
    cases_by_stack: dict[str, set[str]] = defaultdict(set)
    cases: set[str] = set()
    found = {"old": 0, "new": 0}
    expected = 0
    trap_cases: set[str] = set()
    graded = results["cases"] if results else {}
    for k in keys:
        for f in k.get("findings", []):
            if f.get("category") in cats and not f.get("recall_only"):
                cases.add(k["case"])
                s = stack_of(f["file"])
                if s:
                    cases_by_stack[s].add(k["case"])
                if k["case"] in graded:
                    expected += 1
                    for tag in ("old", "new"):
                        if f["id"] not in graded[k["case"]][tag]["missed"]:
                            found[tag] += 1
        for t in k.get("traps", []):
            if t.get("kind") in kinds:
                cases.add(k["case"])
                trap_cases.add(k["case"])
                s = stack_of(t["file"])
                if s:
                    cases_by_stack[s].add(k["case"])
    trap_hits = {tag: sum(sum(1 for kind in graded[c][tag]["trap_kinds"] if kind in kinds)
                          for c in trap_cases if c in graded) for tag in ("old", "new")}
    return {"cases": cases, "by_stack": cases_by_stack, "found": found, "expected": expected,
            "trap_cases": trap_cases, "trap_hits": trap_hits}


def reliability(check: dict, m: dict, extra: int = 0) -> str:
    if check.get("planned"):
        return "planned"
    n = len(m["cases"]) + extra
    return "measured" if n >= 2 else "one case" if n == 1 else "not measured"


def result_text(m: dict, results: dict | None) -> str:
    if not results:
        return ""
    parts = []
    if m["expected"]:
        parts.append(f"found {m['found']['old']}/{m['expected']} → {m['found']['new']}/{m['expected']}")
    if m["trap_cases"]:
        parts.append(f"reported traps {m['trap_hits']['old']} → {m['trap_hits']['new']}")
    return "; ".join(parts)


def stack_cell(check: dict, stack: str, m: dict, real: dict | None = None) -> str:
    if check.get("planned"):
        return "planned"
    written = check.get("stacks", {})
    if stack in written:
        kind = written[stack]
    elif "generic" in written and stack not in ("ts", "react"):
        kind = "method"
    elif "generic" in written:
        kind = "method, untested stack"
    else:
        return "—"
    n = len(m["by_stack"].get(stack, ()))
    r = len(real["by_stack"].get(stack, ())) if real else 0
    counts = [f"{n}" if n else "", f"{r} real" if r else ""]
    counts = " + ".join(c for c in counts if c)
    return f"{kind} · {counts}" if counts else kind


def merge_exports(check: dict, exports: list[dict], source: str) -> dict:
    """measure_export over every export of one source."""
    out = {"cases": set(), "by_stack": defaultdict(set), "versions": {}}
    for e in exports:
        if e["source"] != source:
            continue
        m = measure_export(check, e)
        out["cases"] |= m["cases"]
        for st, names in m["by_stack"].items():
            out["by_stack"][st] |= names
        out["versions"].update(m["versions"])
    return out


def render(checks: dict, keys: list[dict], results: dict | None, exports: list[dict] = ()) -> str:
    clean = defaultdict(list)
    for k in keys:
        if k.get("clean"):
            clean[SKILL_REVIEWER.get(k.get("skill"), "all")].append(k["case"])
    real_clean = defaultdict(list)
    for e in exports:
        if e["source"] == "real":
            for name, case in e["cases"].items():
                if case.get("clean"):
                    real_clean[case["reviewer"]].append(name)
    stacks = checks["stacks"]
    run = f"`{results['run']}` ({results['versions']['old']} → {results['versions']['new']})" if results else "none"
    lines = [
        "# Coverage of the review skills",
        "",
        "Generated by `tools/coverage.py` from `coverage/checks.json`, `answer-keys/`, `benchmarks/results/` and"
        " `benchmarks/results/graded/`. Do not edit by hand.",
        "",
        "## Where the numbers come from",
        "",
        f"- **Synthetic cases** (written for this repository, code public): full run {run}, one run per case"
        " and version.",
    ]
    for e in exports:
        if e["source"] == "synthetic":
            lines.append(f"- **Synthetic, partial re-run** ({', '.join(e['versions'])}): {e['label']}")
    for e in exports:
        if e["source"] == "real":
            lines.append(f"- **Real commits** ({', '.join(e['versions'])}): {e['label']} Case names, paths and"
                         " code stay private; only categories, severities, trap kinds and stacks are published.")
    lines += [
        "",
        "Synthetic cases are small and built around one defect, so they can overstate what a reviewer finds"
        " in real code. Where both exist, the real-commit column is the better estimate. Known gaps:"
        " [docs/KNOWN-GAPS.md](docs/KNOWN-GAPS.md).",
        "",
        "How to read it:",
        "",
        "- **Reliability**: *measured* = at least 2 cases (synthetic and real together) measure the check;"
        " *one case*; *not measured* = the check is written but no case measures it; *planned* = in the plan,"
        " not in any skill yet.",
        "- **Synthetic**: number of cases, then keyed findings found by the old → new version in the full run,"
        " and found / runs in a partial re-run; *reported traps* = findings the check should have prevented"
        " (a trap of its kind reported and not judged real).",
        "- **Real commits**: number of commits, then per version keyed findings found / runs (one keyed"
        " finding in one run counts once), severity misses, and trap hits in the runs of commits that have"
        " such a trap.",
        "- **Stack cells**: *method* = written in the reviewer template and language-independent; *notes* ="
        " written in `references/<stack>.md`; *method, untested stack* = the template applies but the stack has"
        " no notes and no case; *· N* = N synthetic cases measure it on that stack, *N real* = real commits.",
        "- **Clean cases** (no defect, a PASS is expected) catch false findings for a whole reviewer:"
        " synthetic " + ", ".join(f"{r}: {len(v)}" for r, v in sorted(clean.items()))
        + ("; real " + ", ".join(f"{r}: {len(v)}" for r, v in sorted(real_clean.items())) if real_clean else "")
        + ".",
        "",
    ]
    summary = defaultdict(int)
    synthetic_only, on_real, gaps = 0, 0, []
    for reviewer in REVIEWERS:
        rows = [c for c in checks["checks"] if c["reviewer"] == reviewer]
        if not rows:
            continue
        lines += [f"## {reviewer}", "",
                  "| Check | What it checks | Reliability | Synthetic | Real commits | " + " | ".join(stacks) + " | Source |",
                  "|---|---|---|---|---|" + "---|" * len(stacks) + "---|"]
        for c in rows:
            m = measure(c, keys, results)
            partial = merge_exports(c, exports, "synthetic")
            real = merge_exports(c, exports, "real")
            syn_cases = m["cases"] | partial["cases"]
            rel = reliability(c, {"cases": syn_cases}, len(real["cases"]))
            summary[rel] += 1
            if real["cases"]:
                on_real += 1
            elif syn_cases:
                synthetic_only += 1
            syn_text = "; ".join(x for x in (result_text(m, results), export_text(partial)) if x)
            syn = f"{len(syn_cases)}" + (f": {syn_text}" if syn_text else "")
            real_text = export_text(real)
            rl = (f"{len(real['cases'])}" + (f": {real_text}" if real_text else "")) if real["cases"] else "—"
            f_syn = (sum(m["found"].values()), 2 * m["expected"])
            f_real = found_rate(real)
            if f_syn[1] and f_real[1] >= 3 and f_syn[0] / f_syn[1] >= 0.8 and f_real[0] / f_real[1] < 0.5:
                gaps.append(f"`{c['id']}`: synthetic {f_syn[0]}/{f_syn[1]}, real commits {f_real[0]}/{f_real[1]} runs")
            syn_stack = {"by_stack": {s: m["by_stack"].get(s, set()) | partial["by_stack"].get(s, set())
                                      for s in stacks}}
            cells = [f"`{c['id']}`", c["what"], rel, syn, rl]
            cells += [stack_cell(c, s, syn_stack, real) for s in stacks] + [c["source"]]
            lines.append("| " + " | ".join(x.replace("|", "\\|") for x in cells) + " |")
        lines.append("")
    total = sum(summary.values())
    lines += ["## Summary", "",
              f"{total} checks: " + ", ".join(f"{summary[k]} {k}" for k in ("measured", "one case", "not measured", "planned")) + ".",
              f"Measured on real commits: {on_real}. Measured on synthetic cases only: {synthetic_only}.",
              "TypeScript and React have no notes and no cases: every check is at most *method, untested stack* there.",
              ""]
    if gaps:
        lines += ["**Synthetic overstates real** (found in at least 80% on synthetic cases, under 50% on real commits):",
                  ""] + [f"- {g}" for g in gaps] + [""]
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    check_only = "--check" in argv
    args = [a for a in argv if a != "--check"]
    root = Path(args[0]).resolve() if args else Path(__file__).resolve().parent.parent
    checks, keys, results, exports = load(root)
    errors = problems(checks, keys, exports)
    text = render(checks, keys, results, exports)
    out = root / "COVERAGE.md"
    if check_only:
        if not out.exists() or out.read_text(encoding="utf-8") != text:
            errors.append("COVERAGE.md is out of date: run python tools/coverage.py")
    else:
        out.write_text(text, encoding="utf-8", newline="\n")
    for e in errors:
        print(e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
