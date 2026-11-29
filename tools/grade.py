#!/usr/bin/env python3
"""Grade a reviewer report against an answer key.

A report is the final message of a reviewer run, in the format the reviewer
templates prescribe:

    ### Verdict: PASS | FIX BEFORE MERGE | BLOCK
    ### Findings
    #### Critical
    - **[L1] Title**: path/to/file.cs:42
      ...
    #### Important
    #### Minor

Merged core/full reports are also understood: severity sections (`### Critical`
and so on) holding table rows `| ID(s) | Area | file:line | Problem | Fix |`.

The answer key is `answer-keys/<case>.json`; see TESTING.md for its format.

A key finding counts as found when some reported finding in a severity section
points at the same file, at a line within the tolerance (default 3), and passes
the category check: the reviewer prefix of its ID (L, P, S, A, T) when the key
names a reviewer, and at least one of the key's keywords (regular expressions,
case-insensitive) in the finding's text when the key lists keywords.

Usage:
    python tools/grade.py --key answer-keys/<case>.json report.md [report2.md ...]
    python tools/grade.py --key ... --json report.md
    python tools/grade.py --check-key answer-keys/*.json

Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

SEVERITIES = ("Critical", "Important", "Minor")
SEVERITY_RANK = {"Minor": 1, "Important": 2, "Critical": 3}
VERDICTS = ("PASS", "FIX BEFORE MERGE", "BLOCK")
REVIEWER_PREFIX = {
    "logic": "L",
    "performance": "P",
    "security": "S",
    "architecture": "A",
    "test": "T",
}
TRAP_KINDS = ("pre-existing", "generated", "looks-wrong-but-correct", "other")
DEFAULT_TOLERANCE = 3

# path:line or path:line-line; the path needs an extension so that "Runs: 3"
# or a time like 10:30 is not taken for a location.
LOCATION_RE = re.compile(
    r"(?P<path>[\w.\-/\\]*[\w\-]\.[A-Za-z0-9]{1,10}):(?P<line>\d+)(?:\s*[-–]\s*(?P<end>\d+))?"
)
HEADING_RE = re.compile(r"^\s{0,3}(#{1,6})\s+(?P<text>.+?)\s*#*\s*$")
SEVERITY_HEADING_RE = re.compile(r"^\**\s*(Critical|Important|Minor)\b", re.IGNORECASE)
FINDING_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])?\s*\**\s*\[(?P<id>[A-Z]{1,3}\d+)\]")
ID_RE = re.compile(r"\b([A-Z]{1,3}\d+)\b")
VERDICT_RE = re.compile(r"Verdict\**\s*:\s*\**\s*(PASS|FIX BEFORE MERGE|BLOCK)\b", re.IGNORECASE)
TABLE_SEPARATOR_RE = re.compile(r"^\s*\|?\s*:?-{2,}")


class KeyError_(ValueError):
    """The answer key is malformed."""


@dataclass
class Location:
    path: str
    line: int
    end: int

    @classmethod
    def from_key(cls, data: dict, where: str) -> "Location":
        if not isinstance(data.get("file"), str) or not data["file"].strip():
            raise KeyError_(f"{where}: 'file' must be a non-empty string")
        line = data.get("line")
        if not isinstance(line, int) or line < 1:
            raise KeyError_(f"{where}: 'line' must be a positive integer")
        end = data.get("line_end", line)
        if not isinstance(end, int) or end < line:
            raise KeyError_(f"{where}: 'line_end' must be an integer >= 'line'")
        return cls(normalize_path(data["file"]), line, end)


@dataclass
class KeyFinding:
    id: str
    category: str
    severity: str
    locations: list[Location]
    reviewer: str | None = None
    keywords: list[str] = field(default_factory=list)
    summary: str = ""


@dataclass
class Trap:
    kind: str
    location: Location
    note: str = ""


@dataclass
class AnswerKey:
    case: str
    findings: list[KeyFinding]
    traps: list[Trap]
    expected_verdict: list[str]


@dataclass
class ReportedFinding:
    ids: list[str]
    severity: str
    locations: list[Location]
    text: str
    line_no: int  # line in the report, for messages

    @property
    def label(self) -> str:
        return "/".join(self.ids) or f"line {self.line_no}"


@dataclass
class Report:
    verdict: str | None
    findings: list[ReportedFinding]


# --------------------------------------------------------------------------
# Answer key


def normalize_path(path: str) -> str:
    path = path.strip().strip("`'\"").replace("\\", "/")
    while path.startswith("./"):
        path = path[2:]
    return path.lower()


def load_key(path: Path) -> AnswerKey:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise KeyError_(f"{path}: not valid JSON: {exc}") from exc
    return parse_key(data, str(path))


def parse_key(data: object, where: str = "key") -> AnswerKey:
    if not isinstance(data, dict):
        raise KeyError_(f"{where}: top level must be an object")
    case = data.get("case")
    if not isinstance(case, str) or not case:
        raise KeyError_(f"{where}: 'case' must be a non-empty string")

    raw_findings = data.get("findings", [])
    if not isinstance(raw_findings, list):
        raise KeyError_(f"{where}: 'findings' must be a list")
    clean = data.get("clean", not raw_findings)
    if not isinstance(clean, bool):
        raise KeyError_(f"{where}: 'clean' must be true or false")
    if clean and raw_findings:
        raise KeyError_(f"{where}: a clean case must have no findings")
    if not clean and not raw_findings:
        raise KeyError_(f"{where}: a case that is not clean needs at least one finding")

    findings: list[KeyFinding] = []
    seen_ids: set[str] = set()
    for i, raw in enumerate(raw_findings):
        fwhere = f"{where}: findings[{i}]"
        if not isinstance(raw, dict):
            raise KeyError_(f"{fwhere}: must be an object")
        fid = raw.get("id", f"K{i + 1}")
        if not isinstance(fid, str) or fid in seen_ids:
            raise KeyError_(f"{fwhere}: 'id' must be a unique string")
        seen_ids.add(fid)
        category = raw.get("category")
        if not isinstance(category, str) or not category:
            raise KeyError_(f"{fwhere}: 'category' must be a non-empty string")
        severity = raw.get("severity")
        if severity not in SEVERITIES:
            raise KeyError_(f"{fwhere}: 'severity' must be one of {', '.join(SEVERITIES)}")
        locations = [Location.from_key(raw, fwhere)]
        for j, alt in enumerate(raw.get("alt_locations", [])):
            if not isinstance(alt, dict):
                raise KeyError_(f"{fwhere}: alt_locations[{j}] must be an object")
            locations.append(Location.from_key(alt, f"{fwhere}: alt_locations[{j}]"))
        reviewer = raw.get("reviewer")
        if reviewer is not None:
            reviewer = str(reviewer)
            prefix = REVIEWER_PREFIX.get(reviewer.lower(), reviewer.upper())
            if prefix not in REVIEWER_PREFIX.values():
                raise KeyError_(
                    f"{fwhere}: 'reviewer' must be one of {', '.join(REVIEWER_PREFIX)}"
                    f" or a prefix {', '.join(REVIEWER_PREFIX.values())}"
                )
            reviewer = prefix
        keywords = raw.get("keywords", [])
        if not isinstance(keywords, list) or not all(isinstance(k, str) for k in keywords):
            raise KeyError_(f"{fwhere}: 'keywords' must be a list of strings")
        for k in keywords:
            try:
                re.compile(k)
            except re.error as exc:
                raise KeyError_(f"{fwhere}: bad keyword regex {k!r}: {exc}") from exc
        findings.append(
            KeyFinding(
                id=fid,
                category=category,
                severity=severity,
                locations=locations,
                reviewer=reviewer,
                keywords=keywords,
                summary=str(raw.get("summary", "")),
            )
        )

    traps: list[Trap] = []
    raw_traps = data.get("traps", [])
    if not isinstance(raw_traps, list):
        raise KeyError_(f"{where}: 'traps' must be a list")
    for i, raw in enumerate(raw_traps):
        twhere = f"{where}: traps[{i}]"
        if not isinstance(raw, dict):
            raise KeyError_(f"{twhere}: must be an object")
        kind = raw.get("kind")
        if kind not in TRAP_KINDS:
            raise KeyError_(f"{twhere}: 'kind' must be one of {', '.join(TRAP_KINDS)}")
        traps.append(Trap(kind, Location.from_key(raw, twhere), str(raw.get("note", ""))))

    verdict = data.get("expected_verdict", [])
    if isinstance(verdict, str):
        verdict = [verdict]
    if not isinstance(verdict, list) or any(v not in VERDICTS for v in verdict):
        raise KeyError_(f"{where}: 'expected_verdict' must be one or more of {', '.join(VERDICTS)}")

    return AnswerKey(case=case, findings=findings, traps=traps, expected_verdict=verdict)


# --------------------------------------------------------------------------
# Report


def find_locations(text: str) -> list[Location]:
    clean = text.replace("`", "").replace("*", "")
    out = []
    for m in LOCATION_RE.finditer(clean):
        line = int(m.group("line"))
        end = int(m.group("end")) if m.group("end") else line
        if end < line:
            end = line
        out.append(Location(normalize_path(m.group("path")), line, end))
    return out


def parse_report(text: str) -> Report:
    verdict_match = VERDICT_RE.search(text)
    verdict = verdict_match.group(1).upper() if verdict_match else None

    findings: list[ReportedFinding] = []
    severity: str | None = None
    current: ReportedFinding | None = None
    in_fence = False

    def close() -> None:
        nonlocal current
        if current is not None:
            findings.append(current)
            current = None

    for no, line in enumerate(text.splitlines(), start=1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        heading = HEADING_RE.match(line)
        if heading:
            close()
            sev = SEVERITY_HEADING_RE.match(heading.group("text"))
            severity = sev.group(1).capitalize() if sev else None
            continue

        if severity is None:
            continue

        stripped = line.strip()
        if stripped.startswith("|"):
            close()
            if TABLE_SEPARATOR_RE.match(stripped):
                continue
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            first = cells[0] if cells else ""
            if first.lower().startswith("id") or "file:line" in stripped.lower():
                continue  # header row
            ids = ID_RE.findall(first)
            locations = find_locations(stripped)
            if not ids and not locations:
                continue
            findings.append(ReportedFinding(ids, severity, locations, stripped, no))
            continue

        m = FINDING_RE.match(line)
        if m:
            close()
            # The location sits on the header line, after the title.
            current = ReportedFinding([m.group("id")], severity, find_locations(line), line, no)
            continue

        if current is not None:
            current.text += "\n" + line

    close()
    return Report(verdict=verdict, findings=findings)


# --------------------------------------------------------------------------
# Matching


def same_file(reported: str, expected: str) -> bool:
    if reported == expected:
        return True
    # A report may give an absolute path or a path under the repository
    # root; a bare file name is accepted when it is the key's file name.
    return reported.endswith("/" + expected) or expected.endswith("/" + reported)


def location_hits(reported: list[Location], expected: list[Location], tolerance: int) -> bool:
    for r in reported:
        for e in expected:
            if same_file(r.path, e.path) and r.line <= e.end + tolerance and r.end >= e.line - tolerance:
                return True
    return False


def category_ok(rf: ReportedFinding, kf: KeyFinding) -> bool:
    if kf.reviewer and not any(i.startswith(kf.reviewer) and i[len(kf.reviewer):].isdigit() for i in rf.ids):
        return False
    if kf.keywords and not any(re.search(k, rf.text, re.IGNORECASE) for k in kf.keywords):
        return False
    return True


def grade(key: AnswerKey, report: Report, tolerance: int = DEFAULT_TOLERANCE) -> dict:
    matched: dict[str, ReportedFinding] = {}
    location_only: list[str] = []
    used: set[int] = set()

    for kf in key.findings:
        candidates = [
            (i, rf) for i, rf in enumerate(report.findings) if location_hits(rf.locations, kf.locations, tolerance)
        ]
        good = [(i, rf) for i, rf in candidates if category_ok(rf, kf)]
        if good:
            # Prefer a finding not yet used by another key, then the closest severity.
            good.sort(
                key=lambda p: (
                    p[0] in used,
                    abs(SEVERITY_RANK[p[1].severity] - SEVERITY_RANK[kf.severity]),
                )
            )
            i, rf = good[0]
            matched[kf.id] = rf
            used.add(i)
        elif candidates:
            location_only.append(kf.id)

    false_findings = [rf for i, rf in enumerate(report.findings) if i not in used]
    trap_hits = []
    for rf in false_findings:
        for trap in key.traps:
            if location_hits(rf.locations, [trap.location], tolerance):
                trap_hits.append({"finding": rf.label, "severity": rf.severity, "trap": trap.kind})
                break

    severity_exact = severity_over = severity_under = 0
    matched_rows = []
    for kf in key.findings:
        rf = matched.get(kf.id)
        if rf is None:
            continue
        diff = SEVERITY_RANK[rf.severity] - SEVERITY_RANK[kf.severity]
        if diff == 0:
            severity_exact += 1
        elif diff > 0:
            severity_over += 1
        else:
            severity_under += 1
        matched_rows.append(
            {"key": kf.id, "finding": rf.label, "expected": kf.severity, "reported": rf.severity}
        )

    expected_n = len(key.findings)
    by_sev = {s: sum(1 for rf in false_findings if rf.severity == s) for s in SEVERITIES}
    return {
        "case": key.case,
        "verdict": report.verdict,
        "verdict_ok": (report.verdict in key.expected_verdict) if key.expected_verdict else None,
        "expected": expected_n,
        "found": len(matched),
        "recall": (len(matched) / expected_n) if expected_n else None,
        "missed": [kf.id for kf in key.findings if kf.id not in matched],
        "location_only": location_only,
        "matched": matched_rows,
        "severity_accuracy": (severity_exact / len(matched)) if matched else None,
        "severity_over": severity_over,
        "severity_under": severity_under,
        "false_findings": len(false_findings),
        "false_by_severity": by_sev,
        "false_major": by_sev["Critical"] + by_sev["Important"],
        "false_list": [
            {"finding": rf.label, "severity": rf.severity, "locations": [f"{l.path}:{l.line}" for l in rf.locations]}
            for rf in false_findings
        ],
        "trap_hits": trap_hits,
        "reported": len(report.findings),
        "reported_minor": sum(1 for rf in report.findings if rf.severity == "Minor"),
        "unlocated": [rf.label for rf in report.findings if not rf.locations],
    }


def summarize(results: list[dict]) -> dict:
    def mean(values):
        values = [v for v in values if v is not None]
        return sum(values) / len(values) if values else None

    return {
        "runs": len(results),
        "recall": mean(r["recall"] for r in results),
        "false_findings": mean(r["false_findings"] for r in results),
        "false_major": mean(r["false_major"] for r in results),
        "severity_accuracy": mean(r["severity_accuracy"] for r in results),
        "trap_hits": mean(len(r["trap_hits"]) for r in results),
        "reported_minor": mean(r["reported_minor"] for r in results),
        "verdict_ok": mean(None if r["verdict_ok"] is None else float(r["verdict_ok"]) for r in results),
    }


# --------------------------------------------------------------------------
# CLI


def fmt_ratio(value: float | None) -> str:
    return "n/a" if value is None else f"{value:.0%}"


def print_result(name: str, r: dict) -> None:
    print(f"== {name}  (case {r['case']})")
    verdict = r["verdict"] or "not found"
    if r["verdict_ok"] is not None:
        verdict += "  ok" if r["verdict_ok"] else "  UNEXPECTED"
    print(f"   verdict:   {verdict}")
    print(f"   recall:    {r['found']}/{r['expected']} ({fmt_ratio(r['recall'])})")
    for row in r["matched"]:
        mark = "" if row["expected"] == row["reported"] else f"  (expected {row['expected']})"
        print(f"     + {row['key']} <- {row['finding']} {row['reported']}{mark}")
    for kid in r["missed"]:
        note = "  (location matched, category did not)" if kid in r["location_only"] else ""
        print(f"     - {kid} missed{note}")
    print(
        f"   severity:  {fmt_ratio(r['severity_accuracy'])} exact,"
        f" {r['severity_over']} over, {r['severity_under']} under"
    )
    fb = r["false_by_severity"]
    print(
        f"   false:     {r['false_findings']}"
        f" (Critical {fb['Critical']}, Important {fb['Important']}, Minor {fb['Minor']})"
    )
    for item in r["false_list"]:
        locs = ", ".join(item["locations"]) or "no location"
        print(f"     ! {item['finding']} {item['severity']}: {locs}")
    for hit in r["trap_hits"]:
        print(f"     trap hit: {hit['finding']} on a {hit['trap']} trap")
    if r["unlocated"]:
        print(f"   no file:line on: {', '.join(r['unlocated'])}")
    print(f"   minor reported: {r['reported_minor']}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("reports", nargs="*", type=Path, help="reviewer report files (Markdown)")
    parser.add_argument("--key", type=Path, help="answer key JSON")
    parser.add_argument("--tolerance", type=int, default=DEFAULT_TOLERANCE, help="line tolerance (default 3)")
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    parser.add_argument("--check-key", nargs="+", type=Path, metavar="KEY", help="only validate answer keys")
    args = parser.parse_args(argv)

    if args.check_key:
        bad = 0
        for path in args.check_key:
            try:
                load_key(path)
            except (KeyError_, OSError) as exc:
                print(f"FAIL {exc}", file=sys.stderr)
                bad += 1
        print(f"{len(args.check_key) - bad}/{len(args.check_key)} keys valid")
        return 1 if bad else 0

    if not args.key or not args.reports:
        parser.error("give --key and at least one report, or --check-key")
    try:
        key = load_key(args.key)
    except (KeyError_, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    results = []
    for path in args.reports:
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        results.append((str(path), grade(key, parse_report(text), args.tolerance)))

    summary = summarize([r for _, r in results])
    if args.json:
        print(json.dumps({"runs": dict(results), "summary": summary}, indent=2))
        return 0
    for name, r in results:
        print_result(name, r)
    if len(results) > 1:
        print(
            f"== mean over {summary['runs']} runs: recall {fmt_ratio(summary['recall'])},"
            f" false {summary['false_findings']:.1f} (major {summary['false_major']:.1f}),"
            f" severity {fmt_ratio(summary['severity_accuracy'])}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
