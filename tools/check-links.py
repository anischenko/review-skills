#!/usr/bin/env python3
"""Check that relative links in Markdown files point at files that exist.

Scans every *.md file under the repository root (or the paths given), finds
inline links and images `[text](target)`, and reports each relative target
that does not resolve. External links (http, https, mailto), pure anchors
(#section) and links inside code blocks or inline code are skipped.

Usage:
    python tools/check-links.py            # whole repository
    python tools/check-links.py docs a.md  # only these files or folders

Exit code 1 when a link is broken. Standard library only.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", ".vs", "node_modules", "private-evals", "workspace", "runs", "results", "__pycache__"}
LINK_RE = re.compile(r"!?\[(?:[^\]\\]|\\.)*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
INLINE_CODE_RE = re.compile(r"(`+)(?:(?!\1).)+?\1")
EXTERNAL_RE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//)", re.IGNORECASE)


def markdown_files(paths: list[Path]) -> list[Path]:
    out: list[Path] = []
    for path in paths:
        if path.is_file():
            out.append(path)
            continue
        for md in sorted(path.rglob("*.md")):
            if not any(part in SKIP_DIRS for part in md.relative_to(path).parts):
                out.append(md)
    return out


def links(text: str):
    """Yield (line number, target) for each inline link outside code."""
    fence: str | None = None
    for no, line in enumerate(text.splitlines(), start=1):
        stripped = line.lstrip()
        marker = re.match(r"(`{3,}|~{3,})", stripped)
        if marker:
            if fence is None:
                fence = marker.group(1)[0] * len(marker.group(1))
            elif stripped.startswith(fence):
                fence = None
            continue
        if fence is not None:
            continue
        for m in LINK_RE.finditer(INLINE_CODE_RE.sub("", line)):
            yield no, m.group(1)


def check_file(md: Path) -> list[str]:
    errors = []
    text = md.read_text(encoding="utf-8")
    for no, target in links(text):
        if EXTERNAL_RE.match(target) or target.startswith("#"):
            continue
        path_part = unquote(target.split("#", 1)[0].split("?", 1)[0])
        if not path_part:
            continue
        resolved = (md.parent / path_part).resolve()
        if not resolved.exists():
            errors.append(f"{md}:{no}: broken link -> {target}")
    return errors


def main(argv: list[str]) -> int:
    paths = [Path(a) for a in argv] or [ROOT]
    files = markdown_files(paths)
    errors = [e for md in files for e in check_file(md)]
    for e in errors:
        print(e)
    print(f"{len(files)} files checked, {len(errors)} broken link(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
