#!/usr/bin/env python3
"""Turn clones that a change added into recall-only answer-key findings (E4).

Input: the JSON of `arch_scan.py clones --repo R --range BASE..HEAD --json`
run on the case repository at Head. A clone group becomes a key finding when
the change added at least one of its copies: a copy of existing code, or new
code repeated within the change. Tests and DTO-like buckets are left out by
default (repetition there is usually accepted).

Each finding is `recall_only`: grade.py counts it as scan recall, apart from
the planted findings, and a finding that matches it still goes to the judges,
because a clone may be acceptable. Clones measure whether the architecture
reviewer sees duplication, not whether what it reports is right.

Usage:
    python tools/clone-key.py scan.json --case NAME [--bucket other] [--min-tokens 100]
        [--merge answer-keys/<case>.json]

Without --merge the findings are printed. With --merge they replace the key's
earlier recall-only findings and the file is rewritten.

Standard library only.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def findings(scan: dict, buckets: set[str], min_tokens: int) -> list[dict]:
    groups = scan.get("sections", {}).get("clones", {}).get("items", [])
    out = []
    for g in groups:
        if g.get("bucket") not in buckets or g.get("tokens", 0) < min_tokens:
            continue
        added = [i for i in g["instances"] if i.get("status") == "added"]
        if not added:
            continue
        existing = [i for i in g["instances"] if i.get("status") != "added"]
        if not existing and len(added) < 2:
            continue
        first, rest = added[0], added[1:] + existing
        kind = "copy of existing code" if existing else "code repeated within the change"
        out.append({
            "id": f"C{len(out) + 1}",
            "category": "duplicate-code",
            "severity": "Important",
            "reviewer": "architecture",
            "recall_only": True,
            "file": first["file"], "line": first["start"], "line_end": first["end"],
            "alt_locations": [{"file": i["file"], "line": i["start"], "line_end": i["end"]} for i in rest],
            "keywords": [r"duplicat|copy|copied|clone|same (code|logic)|repeat|parallel"],
            "summary": f"{kind}: {g['tokens']} tokens x {g['count']} copies",
        })
    return out


def merge(key: dict, new: list[dict]) -> dict:
    kept = [f for f in key.get("findings", []) if not f.get("recall_only")]
    return {**key, "findings": kept + new}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("scan", type=Path, help="arch_scan.py clones --json output")
    parser.add_argument("--case", required=True)
    parser.add_argument("--bucket", action="append", help="clone buckets to keep (default: other)")
    parser.add_argument("--min-tokens", type=int, default=100, help="smallest clone kept (default 100 tokens)")
    parser.add_argument("--merge", type=Path, metavar="KEY", help="answer key to update")
    args = parser.parse_args(argv)
    scan = json.loads(args.scan.read_text(encoding="utf-8"))
    new = findings(scan, set(args.bucket or ["other"]), args.min_tokens)
    if args.merge:
        key = json.loads(args.merge.read_text(encoding="utf-8"))
        if key.get("case") != args.case:
            print(f"error: {args.merge} is the key of {key.get('case')!r}, not {args.case!r}", file=sys.stderr)
            return 2
        args.merge.write_text(json.dumps(merge(key, new), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"{len(new)} recall-only finding(s) written to {args.merge}")
    else:
        print(json.dumps({"case": args.case, "findings": new}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
