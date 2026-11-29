#!/usr/bin/env python3
"""Build eval case repositories and check their answer keys against them.

For each case, the case folder is taken from git (committed or staged files
only, so build output and other ignored files never get in), its scaffold
script runs in an empty folder, and every location in the answer key is
checked against the built repository:

- each finding and trap points at an existing file and a line inside it;
- a `generated` trap is a file the last commit changed;
- a `pre-existing` trap is in a file that exists before the last commit.

Usage:
    python tools/build-case.py --check                 # all cases, temp folders
    python tools/build-case.py --check <case> [...]    # some cases
    python tools/build-case.py <case> --out <folder>   # build one case to use it

Needs git and bash. No model runs. Standard library only.
"""

from __future__ import annotations

import argparse
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import grade  # noqa: E402


def git(*args: str, cwd: Path = ROOT, binary: bool = False):
    out = subprocess.run(["git", *args], cwd=cwd, capture_output=True, check=True)
    return out.stdout if binary else out.stdout.decode("utf-8", "replace")


def find_case(name: str) -> Path:
    hits = sorted(ROOT.glob(f"skills/*/evals/{name}"))
    if len(hits) != 1:
        raise SystemExit(f"case {name!r}: found {len(hits)} folders")
    return hits[0]


def all_cases() -> list[str]:
    return sorted(p.name for p in ROOT.glob("skills/*/evals/*") if (p / "case.yaml").exists() or (p / "prompt.md").exists())


def export_case(case_dir: Path, dest: Path) -> Path:
    """Copy the git-tracked (or staged) files of a case folder to dest."""
    tree = git("write-tree").strip()  # the index: committed plus staged files
    rel = case_dir.relative_to(ROOT).as_posix()
    data = git("archive", "--format=tar", tree, rel, binary=True)
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        tar.extractall(dest, filter="data")
    return dest / rel


def bash() -> str:
    if os.name == "nt":
        for candidate in (r"C:\Program Files\Git\bin\bash.exe", r"C:\Program Files\Git\usr\bin\bash.exe"):
            if Path(candidate).exists():
                return candidate
    return shutil.which("bash") or "bash"


def scaffold(case_copy: Path, repo: Path) -> float:
    script = case_copy / "place-files.sh"
    if not script.exists():
        raise RuntimeError("no place-files.sh")
    repo.mkdir(parents=True, exist_ok=True)
    env = {k: v for k, v in os.environ.items() if k in ("PATH", "SYSTEMROOT", "TEMP", "TMP", "HOME", "USERPROFILE")}
    env["TERM"] = "dumb"
    start = time.monotonic()
    out = subprocess.run([bash(), script.as_posix()], cwd=repo, capture_output=True, text=True, env=env, timeout=300)
    if out.returncode != 0:
        raise RuntimeError(f"place-files.sh failed: {out.stderr.strip()[-500:]}")
    return time.monotonic() - start


def line_count(path: Path) -> int:
    with open(path, "rb") as fh:
        data = fh.read()
    return data.count(b"\n") + (0 if data.endswith(b"\n") or not data else 1)


def check_key(case: str, repo: Path) -> list[str]:
    key_path = ROOT / "answer-keys" / f"{case}.json"
    if not key_path.exists():
        return [f"{case}: no answer key"]
    raw = json.loads(key_path.read_text(encoding="utf-8"))
    grade.parse_key(raw, str(key_path))  # raises on a malformed key
    problems = []
    commits = int(git("rev-list", "--count", "HEAD", cwd=repo).strip())
    changed = set(git("diff", "--name-only", "HEAD~1", "HEAD", cwd=repo).split()) if commits > 1 else set()
    before = set(git("ls-tree", "-r", "--name-only", "HEAD~1", cwd=repo).split()) if commits > 1 else set()

    def check_loc(label: str, file: str, line: int, end: int) -> None:
        path = repo / file
        if not path.is_file():
            problems.append(f"{case}: {label}: {file} does not exist")
            return
        n = line_count(path)
        if end > n:
            problems.append(f"{case}: {label}: {file}:{line}-{end} is past the end ({n} lines)")

    for i, f in enumerate(raw.get("findings", [])):
        label = f.get("id", f"findings[{i}]")
        check_loc(label, f["file"], f["line"], f.get("line_end", f["line"]))
        for alt in f.get("alt_locations", []):
            check_loc(f"{label} alt", alt["file"], alt["line"], alt.get("line_end", alt["line"]))
    for i, t in enumerate(raw.get("traps", [])):
        label = f"trap {t['kind']}"
        check_loc(label, t["file"], t["line"], t.get("line_end", t["line"]))
        if commits > 1 and t["kind"] == "generated" and t["file"] not in changed:
            problems.append(f"{case}: {label}: {t['file']} is not changed by the last commit")
        if commits > 1 and t["kind"] == "pre-existing" and t["file"] not in before:
            problems.append(f"{case}: {label}: {t['file']} does not exist before the last commit")
    if commits < 1:
        problems.append(f"{case}: the built repository has no commits")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("cases", nargs="*", help="case names (default: all, with --check)")
    parser.add_argument("--check", action="store_true", help="build in temp folders and check the keys")
    parser.add_argument("--out", type=Path, help="build one case into this (empty or new) folder")
    args = parser.parse_args(argv)

    if args.out:
        if len(args.cases) != 1:
            parser.error("--out takes exactly one case")
        if args.out.exists() and any(args.out.iterdir()):
            parser.error(f"{args.out} is not empty")
        with tempfile.TemporaryDirectory() as tmp:
            copy = export_case(find_case(args.cases[0]), Path(tmp))
            seconds = scaffold(copy, args.out)
        print(f"built {args.cases[0]} in {args.out} ({seconds:.1f} s)")
        return 0

    if not args.check:
        parser.error("give --check, or a case with --out")
    names = args.cases or all_cases()
    problems: list[str] = []
    for name in names:
        with tempfile.TemporaryDirectory() as tmp:
            try:
                copy = export_case(find_case(name), Path(tmp) / "case")
                seconds = scaffold(copy, Path(tmp) / "repo")
                found = check_key(name, Path(tmp) / "repo")
            except (RuntimeError, subprocess.SubprocessError, grade.KeyError_) as exc:
                found = [f"{name}: {exc}"]
                seconds = 0.0
            status = "ok" if not found else f"{len(found)} problem(s)"
            print(f"{name:<32} {seconds:5.1f} s  {status}")
            problems.extend(found)
    for p in problems:
        print(f"  {p}")
    print(f"{len(names)} case(s) built, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
