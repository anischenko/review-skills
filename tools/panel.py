#!/usr/bin/env python3
"""Merge the verdicts of several judges into one adjudication file (E3).

Each judge gets the same blind export (`grade.py --export-pending`) and the
case repository, follows tools/judge-brief.md, and writes
`{"case", "judge", "verdicts": [{file, line, title, verdict, reason, failure}]}`.

Rules:
- A `real` verdict counts only with a `failure`: the line and how it fails
  (input or state -> wrong result). Without it the verdict counts as `unsure`.
- The panel verdict is the verdict of more than half of the judges; otherwise
  `unsure`. A judge that gave no verdict on a finding counts as `unsure`.
- With two judges, a disagreement is listed for a third judge
  (`--export-disputed`); after the third file is added, the majority decides.
- Agreement is reported as the share of findings where all judges agree and as
  Fleiss' kappa.

Usage:
    python tools/panel.py judge1.json judge2.json [judge3.json] --out adjudications/<case>.json
        [--export-disputed disputed.json --pending pending.json]

Standard library only.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

VERDICTS = ("real", "false", "unsure")


def ident(v: dict) -> tuple:
    title = " ".join("".join(c if c.isalnum() else " " for c in v.get("title", "").lower()).split())
    return (v.get("file", "").replace("\\", "/").lower(), v.get("line", 0), title)


def counted(v: dict | None) -> str:
    """The verdict as the panel counts it: `real` needs a failure."""
    if not v or v.get("verdict") not in VERDICTS:
        return "unsure"
    if v["verdict"] == "real" and not str(v.get("failure", "")).strip():
        return "unsure"
    return v["verdict"]


def majority(votes: list[str]) -> str:
    verdict, n = Counter(votes).most_common(1)[0]
    return verdict if n * 2 > len(votes) else "unsure"


def fleiss_kappa(rows: list[list[str]]) -> float | None:
    """Fleiss' kappa for rows of equal length (one vote per judge)."""
    if not rows or len(rows[0]) < 2:
        return None
    n = len(rows[0])
    counts = [[r.count(c) for c in VERDICTS] for r in rows]
    p_items = [(sum(x * x for x in c) - n) / (n * (n - 1)) for c in counts]
    p_bar = sum(p_items) / len(rows)
    shares = [sum(c[j] for c in counts) / (len(rows) * n) for j in range(len(VERDICTS))]
    p_e = sum(s * s for s in shares)
    return 1.0 if p_e == 1 else (p_bar - p_e) / (1 - p_e)


def merge(judges: list[dict]) -> tuple[dict, list[dict]]:
    names = [j.get("judge") or f"judge{i + 1}" for i, j in enumerate(judges)]
    if len(set(names)) != len(names):
        raise ValueError("judge names must differ")
    cases = {j.get("case") for j in judges}
    if len(cases) != 1:
        raise ValueError(f"files are for different cases: {sorted(map(str, cases))}")
    by_judge = [{ident(v): v for v in j.get("verdicts", [])} for j in judges]
    order: list[tuple] = []
    for table in by_judge:
        order += [k for k in table if k not in order]

    merged, disputed, rows = [], [], []
    for k in order:
        given = [table.get(k) for table in by_judge]
        votes = [counted(v) for v in given]
        rows.append(votes)
        first = next(v for v in given if v)
        verdict = majority(votes)
        reasons = [f"{name}: {v.get('reason', '')}".strip() for name, v in zip(names, given) if v]
        failure = next((v["failure"] for v, vote in zip(given, votes) if vote == "real" and verdict == "real"), "")
        row = {"file": first.get("file", ""), "line": first.get("line", 0), "title": first.get("title", ""),
               "verdict": verdict, "reason": " | ".join(reasons), "votes": dict(zip(names, votes))}
        if failure:
            row["failure"] = failure
        merged.append(row)
        if len(set(votes)) > 1:
            disputed.append({key: first[key] for key in ("file", "line", "title", "text") if key in first})

    agree = sum(1 for r in rows if len(set(r)) == 1)
    kappa = fleiss_kappa(rows)
    panel = {"judges": names, "findings": len(rows), "all_agree": agree,
             "agreement": round(agree / len(rows), 3) if rows else None,
             "kappa": None if kappa is None else round(kappa, 3)}
    return {"case": cases.pop(), "adjudicator": "panel: " + ", ".join(names), "panel": panel,
            "verdicts": merged}, disputed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("judges", nargs="+", type=Path, help="one verdict file per judge")
    parser.add_argument("--out", type=Path, required=True, help="merged adjudication file")
    parser.add_argument("--export-disputed", type=Path, metavar="OUT",
                        help="write findings the judges disagree on, for one more judge")
    parser.add_argument("--pending", type=Path,
                        help="the blind export the judges got; disputed findings take their text from it")
    args = parser.parse_args(argv)
    try:
        judges = [json.loads(p.read_text(encoding="utf-8")) for p in args.judges]
        result, disputed = merge(judges)
    except (OSError, ValueError, StopIteration) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    p = result["panel"]
    print(f"{p['findings']} finding(s), judges {', '.join(p['judges'])}: all agree on {p['all_agree']}"
          f" ({p['agreement']}), kappa {p['kappa']}")
    counts = Counter(v["verdict"] for v in result["verdicts"])
    print("panel verdicts: " + ", ".join(f"{k} {counts[k]}" for k in VERDICTS))
    if args.export_disputed:
        if args.pending:
            texts = {ident(f): f.get("text", "") for f in
                     json.loads(args.pending.read_text(encoding="utf-8")).get("findings", [])}
            for d in disputed:
                d.setdefault("text", texts.get(ident(d), ""))
        args.export_disputed.write_text(json.dumps({"case": result["case"], "findings": disputed}, indent=2,
                                                   ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"{len(disputed)} disputed finding(s) written to {args.export_disputed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
