#!/usr/bin/env python3
"""arch_scan.py - deterministic candidate scanner for architecture reviews (.NET, Razor, JS).

Measure first, then reason: this script lists candidate places (duplicates, growth,
over-engineering signals, structure problems); a reviewer judges each one. Results are
candidates, not verdicts. It never builds or runs the scanned code, never writes into the
scanned folder, and runs only read-only git commands (log, diff, show, ls-files, blame,
rev-parse). Python 3.10+, standard library only.

Usage:
  py arch_scan.py clones    --root DIR [--repo R --range BASE..HEAD] [--min-tokens 60] [--min-lines 8]
  py arch_scan.py files     --root DIR [--near-dup BIN]
  py arch_scan.py growth    --repo R --range A..B
  py arch_scan.py history   --repo R [--since DATE]
  py arch_scan.py structure --root DIR [--rules RULES.json]
  py arch_scan.py smells    --root DIR [--repo R --range BASE..HEAD]
  py arch_scan.py all       --root DIR [--repo R [--range BASE..HEAD] [--since DATE]] [--rules RULES.json]

Common options: --json (machine output), --top N (rows per section, default 30),
--exclude GLOB (repeatable, added to the default exclusions), --no-default-excludes.
Exclusion globs: "Dir/" matches a folder anywhere, "a/b/" a folder sequence, "*.ext" a file
name, and a glob containing "/" the whole relative path (case-insensitive).

  clones     fragment clones (Type 1-2: identifiers and literals normalized), ranked by
             tokens x instances; with --range only groups touching lines added in the range,
             each instance marked added/existing.
  files      near-identical whole files with the same name in different folders; --near-dup
             BIN uses the Microsoft near-duplicate-code-detector build (folder holding
             lex-tokenizer/ and detector/) on all files instead.
  growth     added/deleted/net lines per project, largest new files, moved-line share.
  history    hotspots (changes x current lines) and cross-project change coupling.
  structure  ProjectReference cycles, forbidden references (rules: {"forbidden":
             [{"from": "glob", "to": "glob"}]}, globs match project name or .csproj path),
             using-edge candidates (with rules), namespace/folder mismatches.
  smells     single-implementation interfaces, pass-through classes, single-subclass base
             classes, Helper/Manager/Factory/... counts per folder.

With --range, the files under --root are assumed to be the checkout of HEAD.
"""

import argparse
import bisect
import fnmatch
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import time
from array import array
from collections import Counter, defaultdict, deque
from pathlib import Path

SOURCE_EXT = {".cs", ".cshtml", ".razor", ".js", ".mjs", ".cjs"}
DEFAULT_EXCLUDES = [
    "Migrations/", "*.Designer.cs", "*.g.cs", "*.g.i.cs", "Reference.cs", "AssemblyInfo.cs",
    "GlobalUsings*.cs", "wwwroot/lib/", "node_modules/", "*.min.js", "*.map", "bin/", "obj/",
    "dist/", "packages/", ".git/", ".vs/", "*ModelSnapshot.cs", "Snapshots/", "*.verified.*",
    "*.received.*",
]
GIT_READONLY = {"log", "diff", "show", "ls-files", "blame", "rev-parse"}
MAX_FILE_BYTES = 2_000_000
KEYWORDS = frozenset("""
abstract as async await base bool break byte case catch char checked class const continue decimal
default delegate do double else enum event explicit extern false finally fixed float for foreach get
goto if implicit in init int interface internal is lock long namespace new null object operator out
override params partial private protected public readonly record ref return sbyte sealed set short
sizeof stackalloc static string struct switch this throw true try typeof uint ulong unchecked unsafe
ushort using var virtual void volatile when where while yield let function export import from of
undefined instanceof delete extends super constructor arguments nameof value global
""".split())

# ---------------------------------------------------------------- lexing

COMMENT = r"//[^\n]*|/\*.*?\*/|@\*.*?\*@|<!--.*?-->"
STRING = (r'\$*"""(?:.*?)"""|(?:\$@|@\$|@)"(?:[^"]|"")*"|\$?"(?:[^"\\\n]|\\.)*"'
          r"|'(?:[^'\\\n]|\\.)*'|`(?:[^`\\]|\\.)*`")
TOKEN_RE = re.compile(
    rf"(?P<ws>\s+)|(?P<com>{COMMENT})|(?P<str>{STRING})"
    r"|(?P<num>0[xXbB][0-9a-fA-F_]+[uUlL]*|\d[\d_]*(?:\.\d[\d_]*)?(?:[eE][+-]?\d+)?[fFdDmMuUlLnN]*)"
    r"|(?P<id>[^\W\d]\w*)"
    r"|(?P<op>>>>=|===|!==|\?\?=|<<=|\.\.\.|=>|==|!=|<=|>=|&&|\|\||\?\?|\?\.|\+\+|--|[-+*/%&|^]=|<<|::|\S)",
    re.S)
COMSTR_RE = re.compile(rf"(?P<com>{COMMENT})|(?P<str>{STRING})", re.S)


def lex(text):
    """Yield (kind, text, line) for each code token; kind is id, str, num or op."""
    line, pos = 1, 0
    for m in TOKEN_RE.finditer(text):
        kind = m.lastgroup
        if kind == "ws" or kind == "com":
            continue
        s = m.start()
        line += text.count("\n", pos, s)
        pos = s
        yield kind, m.group(), line


def blank(text):
    """Replace comments and string contents with spaces, keeping offsets and newlines."""
    def rep(m):
        s = m.group()
        body = re.sub(r"[^\n]", " ", s)
        return body if m.lastgroup == "com" or len(s) < 2 else s[0] + body[1:-1] + s[-1]
    return COMSTR_RE.sub(rep, text)


def line_at(text, pos):
    return text.count("\n", 0, pos) + 1

# ---------------------------------------------------------------- files and git


class Excluder:
    def __init__(self, patterns):
        self.patterns = [p.lower().replace("\\", "/") for p in patterns]
        self.cache = {}

    def __call__(self, rel):
        hit = self.cache.get(rel)
        if hit is None:
            hit = self.cache[rel] = self._match(rel.lower())
        return hit

    def _match(self, low):
        parts = low.split("/")
        dirs, name = parts[:-1], parts[-1]
        for p in self.patterns:
            if p.endswith("/"):
                seg = p.strip("/").split("/")
                for i in range(len(dirs) - len(seg) + 1):
                    if all(fnmatch.fnmatchcase(dirs[i + j], s) for j, s in enumerate(seg)):
                        return True
            elif "/" in p:
                if fnmatch.fnmatchcase(low, p.lstrip("/")):
                    return True
            elif name and fnmatch.fnmatchcase(name, p):
                return True
        return False


def walk(root, exc, exts):
    """Relative posix paths of files under root with one of exts, skipping exclusions."""
    out = []
    for dp, dns, fns in os.walk(root):
        rd = os.path.relpath(dp, root).replace("\\", "/")
        rd = "" if rd == "." else rd + "/"
        dns[:] = sorted(d for d in dns if not exc(rd + d + "/"))
        out.extend(rd + fn for fn in sorted(fns)
                   if os.path.splitext(fn)[1].lower() in exts and not exc(rd + fn))
    return out


def read(path):
    """File text, or None if unreadable, too large or marked <auto-generated> in its first 5 lines."""
    try:
        if os.path.getsize(path) > MAX_FILE_BYTES:
            return None
        with open(path, encoding="utf-8-sig", errors="replace") as f:
            text = f.read()
    except OSError:
        return None
    return None if "<auto-generated" in "\n".join(text.split("\n", 5)[:5]) else text


def git(repo, *args):
    if args[0] not in GIT_READONLY:
        raise ValueError(f"git {args[0]} is not a read-only command")
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_PAGER="cat")
    r = subprocess.run(["git", "-C", str(repo), "-c", "core.quotepath=off", *args],
                       capture_output=True, env=env)
    if r.returncode:
        raise SystemExit(f"git {' '.join(args)} failed: {r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout.decode("utf-8", "replace")


def range_args(rng):
    if "..." in rng:
        return [rng]
    if ".." not in rng:
        raise SystemExit(f"--range must look like BASE..HEAD, got {rng!r}")
    base, head = rng.split("..", 1)
    return [base, head or "HEAD"]


HUNK_RE = re.compile(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


class Ctx:
    def __init__(self, a):
        self.a = a
        self.root = Path(os.path.realpath(a.root)) if getattr(a, "root", None) else None
        self.repo = getattr(a, "repo", None)
        self.rng = getattr(a, "range", None)
        self.exc = Excluder(([] if a.no_default_excludes else DEFAULT_EXCLUDES) + a.exclude)
        self._src = None
        self._prefix = None

    def sources(self):
        """{relative path: text} for all source files under root (cached)."""
        if self._src is None:
            self._src = {}
            for rel in walk(self.root, self.exc, SOURCE_EXT):
                text = read(self.root / rel)
                if text is not None:
                    self._src[rel] = text
        return self._src

    def to_root(self, gpath):
        """Map a repository-relative git path to a root-relative path (None if outside root)."""
        if self._prefix is None:
            top = os.path.realpath(git(self.repo, "rev-parse", "--show-toplevel").strip())
            rel = os.path.relpath(self.root, top).replace("\\", "/")
            if rel.startswith(".."):
                raise SystemExit("--root must be inside --repo")
            self._prefix = "" if rel == "." else rel.lower() + "/"
        if not self._prefix:
            return gpath
        return gpath[len(self._prefix):] if gpath.lower().startswith(self._prefix) else None

    def added_lines(self):
        """{root-relative path: [(first, last), ...]} for lines added in the range."""
        out = git(self.repo, "diff", "-U0", "-M", "--no-color", "--no-ext-diff", "--no-textconv",
                  *range_args(self.rng))
        res, cur, header = defaultdict(list), None, False
        for line in out.splitlines():
            if line.startswith("diff --git"):
                header, cur = True, None
            elif header and line.startswith("+++ "):
                p = line[4:].rstrip("\t")
                cur = self.to_root(p[2:]) if p.startswith("b/") else None
            elif line.startswith("@@"):
                header = False
                m = HUNK_RE.match(line)
                if m and cur:
                    n = 1 if m.group(2) is None else int(m.group(2))
                    if n:
                        res[cur].append((int(m.group(1)), int(m.group(1)) + n - 1))
        return res

    def changed_files(self):
        out = git(self.repo, "diff", "--name-only", "-M", "--diff-filter=d", "--no-ext-diff",
                  *range_args(self.rng))
        return {r for r in (self.to_root(p) for p in out.splitlines() if p) if r}

# ---------------------------------------------------------------- output


def section(key, title, items, headers, fmt, note=""):
    return {"key": key, "title": title, "items": items, "headers": headers,
            "rows": [fmt(i) for i in items], "note": note}


def cell(v):
    return str(v).replace("|", "\\|").replace("\n", " ")


def render_md(sections, top):
    out = []
    for s in sections:
        out.append(f"## {s['title']}")
        if s["note"]:
            out.append(s["note"])
        if not s["rows"]:
            out.extend(["_none_", ""])
            continue
        out.append("| # | " + " | ".join(s["headers"]) + " |")
        out.append("|---" * (len(s["headers"]) + 1) + "|")
        for i, row in enumerate(s["rows"][:top], 1):
            out.append(f"| {i} | " + " | ".join(cell(v) for v in row) + " |")
        if len(s["rows"]) > top:
            out.append(f"_{len(s['rows']) - top} more not shown (--top)_")
        out.append("")
    return "\n".join(out)


def render_json(cmd, sections, top):
    return json.dumps({"command": cmd, "sections": {
        s["key"]: {"title": s["title"], "total": len(s["items"]), "note": s["note"],
                   "items": s["items"][:top]} for s in sections}}, indent=1, ensure_ascii=False)


def short_list(xs, n=4):
    return ", ".join(xs[:n]) + (f" (+{len(xs) - n} more)" if len(xs) > n else "")

# ---------------------------------------------------------------- clones

MOD, BASE = (1 << 61) - 1, 1_000_003


def window_hashes(t, k):
    if len(t) < k:
        return []
    h = 0
    for x in t[:k]:
        h = (h * BASE + x) % MOD
    out, bk = [h], pow(BASE, k - 1, MOD)
    for i in range(k, len(t)):
        h = ((h - t[i - k] * bk) * BASE + t[i]) % MOD
        out.append(h)
    return out


def winnow(hs, g):
    """Positions of the rightmost minimal hash in every window of g hashes (Schleimer et al.)."""
    sel, dq, last = [], deque(), -1
    for i, h in enumerate(hs):
        while dq and hs[dq[-1]] >= h:
            dq.pop()
        dq.append(i)
        if dq[0] <= i - g:
            dq.popleft()
        if i >= g - 1 and dq[0] != last:
            last = dq[0]
            sel.append(last)
    return sel


def _match_len(arrs, starts, limit, forward):
    """How many tokens all arrays agree on from starts, forward or backward, up to limit."""
    n = 0
    while n < limit:
        c = min(64, limit - n)
        if forward:
            sl = [a[s + n:s + n + c] for a, s in zip(arrs, starts)]
        else:
            sl = [a[s - n - c:s - n] for a, s in zip(arrs, starts)]
        ref = sl[0]
        if all(x == ref for x in sl[1:]):
            n += c
            continue
        for j in range(c):
            idx = j if forward else c - 1 - j
            if any(x[idx] != ref[idx] for x in sl[1:]):
                return n + j
    return n


def _extend(seqs, occ, k):
    """Grow equal k-token seeds (sorted (file, pos)) jointly into a maximal common region."""
    arrs = [seqs[f] for f, _ in occ]
    cap = min((p2 - p1 - k for (f1, p1), (f2, p2) in zip(occ, occ[1:]) if f1 == f2), default=1 << 40)
    back = _match_len(arrs, [p for _, p in occ], min(min(p for _, p in occ), cap), False)
    room = min(len(a) - p - k for a, (_, p) in zip(arrs, occ))
    fwd = _match_len(arrs, [p + k for _, p in occ], min(room, cap - back), True)
    return tuple((f, p - back, p + k + fwd) for f, p in occ), k + back + fwd


def _candidate_sets(occ, k):
    spread, last = [], (-1, 0)
    for f, p in occ:
        if f != last[0] or p >= last[1] + k:
            spread.append((f, p))
            last = (f, p)
    first = sorted({f: (f, p) for f, p in reversed(occ)}.values())  # fallback for periodic code
    if len(spread) >= 2:
        yield spread
    if len(first) >= 2 and first != spread:
        yield first


def find_clones(seqs, lines, min_tokens, min_lines):
    """Clone groups as (token length, ((file index, start token, end token), ...)), longest first."""
    g = max(1, min_tokens // 4)
    k = max(1, min_tokens - g + 1)  # any common run of min_tokens shares at least one fingerprint
    index = {}
    for fi, t in enumerate(seqs):
        if len(t) < min_tokens:
            continue
        hs = window_hashes(t, k)
        for p in winnow(hs, g):
            code, v = fi << 32 | p, index.get(hs[p])
            if v is None:
                index[hs[p]] = code
            elif type(v) is int:
                index[hs[p]] = [v, code]
            else:
                v.append(code)
    found = {}
    for v in index.values():
        if type(v) is int:
            continue
        sub = defaultdict(list)
        for code in v:
            f, p = code >> 32, code & 0xFFFFFFFF
            sub[seqs[f][p:p + k].tobytes()].append((f, p))
        for occ in sub.values():
            for cand in _candidate_sets(sorted(occ), k):
                inst, length = _extend(seqs, cand, k)
                span = max(lines[f][e - 1] - lines[f][s] + 1 for f, s, e in inst)
                if length >= min_tokens and span >= min_lines:
                    found.setdefault(inst, length)
    kept, cover = [], defaultdict(list)
    for inst, length in sorted(found.items(), key=lambda x: (-x[1], -len(x[0]), x[0])):
        if all(any(s0 <= s and e <= e0 for s0, e0 in cover[f]) for f, s, e in inst):
            continue  # every instance already lies inside a longer reported clone
        kept.append((length, inst))
        for f, s, e in inst:
            cover[f].append((s, e))
    return kept


TEST_DIR_RE = re.compile(r"(?i)(.*[._-])?(tests?|specs?|__tests__)$")
TEST_FILE_RE = re.compile(r"Tests?\.cs$|\.(test|spec)\.[cm]?js$", re.I)
DTO_SUFFIX_RE = re.compile(r"(Dto|DTO|ViewModel|Model|Request|Response)$")
DTO_DIRS = {"models", "viewmodels", "dtos", "dto"}
DECL_RE = re.compile(r"\b(?:class|record|struct)\s+(\w+)")


def is_test(rel):
    *dirs, name = rel.split("/")
    return bool(TEST_FILE_RE.search(name)) or any("Tests" in d or TEST_DIR_RE.match(d) for d in dirs)


def bucket_of(rel, start, end, src, decls):
    if is_test(rel):
        return "test"
    *dirs, name = rel.split("/")
    if any(d.lower() in DTO_DIRS for d in dirs) or DTO_SUFFIX_RE.search(name.rsplit(".", 1)[0]):
        return "dto"
    if rel not in decls:
        text = src[rel]
        decls[rel] = [(line_at(text, m.start()), m.group(1)) for m in DECL_RE.finditer(text)]
    before = [n for ln, n in decls[rel] if ln <= start]
    inside = [n for ln, n in decls[rel] if start < ln <= end]
    name = before[-1] if before else (inside[0] if inside else "")
    return "dto" if DTO_SUFFIX_RE.search(name) else "other"


IMPORT_RE = re.compile(  # using directives, @using, one-line JS imports: boilerplate, not clones
    r"(?m)^[^\S\n]*(?:(?:global[^\S\n]+)?using[^\S\n]+(?:static[^\S\n]+)?[\w.]+(?:[^\S\n]*=[^\S\n]*[\w.<>, ]+)?"
    r"[^\S\n]*;|@using[^\S\n]+[\w.]+|import[^\S\n][^\n;]*;?)[^\S\n]*$")


def cmd_clones(ctx):
    a, src = ctx.a, ctx.sources()
    rels, seqs, lines, vocab = sorted(src), [], [], {}
    for rel in rels:
        t, ln = array("i"), array("i")
        for kind, tok, line in lex(IMPORT_RE.sub("", src[rel])):
            key = tok if kind == "op" or tok in KEYWORDS else ("\0ID" if kind == "id" else "\0LIT")
            t.append(vocab.setdefault(key, len(vocab) + 1))
            ln.append(line)
        seqs.append(t)
        lines.append(ln)
    groups = find_clones(seqs, lines, a.min_tokens, a.min_lines)
    added = ctx.added_lines() if ctx.rng else None
    items, decls, order = [], {}, {"other": 0, "dto": 1, "test": 2}
    for length, inst in groups:
        insts = []
        for f, s, e in inst:
            rel, ls, le = rels[f], lines[f][s], lines[f][e - 1]
            d = {"file": rel, "start": ls, "end": le, "bucket": bucket_of(rel, ls, le, src, decls)}
            if added is not None:
                hit = any(a0 <= le and ls <= a1 for a0, a1 in added.get(rel, ()))
                d["status"] = "added" if hit else "existing"
            insts.append(d)
        status = {i.get("status") for i in insts}
        if added is not None and "added" not in status:
            continue
        kinds = {i["bucket"] for i in insts}
        b = "other" if "other" in kinds else ("test" if kinds == {"test"} else "dto")
        items.append({"bucket": b, "tokens": length, "count": len(insts), "score": length * len(insts),
                      "lines": max(i["end"] - i["start"] + 1 for i in insts),
                      "added_copy_of_existing": status == {"added", "existing"}, "instances": insts})
    items.sort(key=lambda g: (added is not None and not g["added_copy_of_existing"], order[g["bucket"]],
                              -g["score"], g["instances"][0]["file"], g["instances"][0]["start"]))
    for g in items:
        g["instances"] = g["instances"][:20]

    def fmt(g):
        locs = [f"{i['file']}:{i['start']}-{i['end']}" + (f" ({i['status']})" if "status" in i else "")
                for i in g["instances"]]
        more = f" (+{g['count'] - 4} more)" if g["count"] > 4 else ""
        return [g["bucket"], g["tokens"], g["lines"], g["count"], ", ".join(locs[:4]) + more]
    note = (f"{len(src)} files, {sum(len(t) for t in seqs)} tokens; min {a.min_tokens} tokens, "
            f"{a.min_lines} lines; identifiers and literals normalized.")
    if added is not None:
        note += f" Range {ctx.rng}: groups touching added lines; added copies of existing code first."
    return [section("clones", "Clone groups", items, ["bucket", "tokens", "lines", "copies", "instances"],
                    fmt, note)]

# ---------------------------------------------------------------- whole files


def jaccard(a, b):
    """(set Jaccard, multiset Jaccard) of two Counters."""
    common = a.keys() & b.keys()
    union = len(a) + len(b) - len(common)
    inter = sum(min(a[x], b[x]) for x in common)
    total = sum(a.values()) + sum(b.values()) - inter
    return (len(common) / union if union else 1.0), (inter / total if total else 1.0)


def clusters(nodes, pairs):
    parent = {n: n for n in nodes}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for x, y in pairs:
        parent[find(x)] = find(y)
    groups = defaultdict(list)
    for n in nodes:
        groups[find(n)].append(n)
    return sorted((sorted(g) for g in groups.values() if len(g) > 1), key=lambda g: g[0])


def cmd_files(ctx):
    items = near_dup_external(ctx) if ctx.a.near_dup else near_dup_by_name(ctx)
    order = {"identical": 0, "near-identical": 1, "diverged": 2}
    items.sort(key=lambda i: (order[i["kind"]], -i["size"] * (len(i["files"]) - 1), i["files"]))
    note = ("Microsoft near-duplicate-code-detector on all files; size = lines." if ctx.a.near_dup else
            "Same file name in different folders; Jaccard on identifier/literal tokens "
            "(near-identical: set >= 0.8 and multiset >= 0.7; diverged: multiset 0.5-0.7); size = tokens.")
    return [section("files", "Near-duplicate files", items,
                    ["kind", "files", "size", "set J", "multiset J", "paths"],
                    lambda i: [i["kind"], len(i["files"]), i["size"], i["set"], i["multiset"],
                               short_list(i["files"])], note)]


def near_dup_by_name(ctx):
    src, by_name, items = ctx.sources(), defaultdict(list), []
    for rel in src:
        by_name[rel.rsplit("/", 1)[-1].lower()].append(rel)
    for rels in by_name.values():
        if not 2 <= len(rels) <= 300:
            continue
        info = {}
        for rel in rels:
            raw, vals = [], Counter()
            for kind, tok, _ in lex(src[rel]):
                raw.append(tok)
                if kind != "op" and tok not in KEYWORDS:
                    vals[tok] += 1
            if len(raw) >= 20:
                info[rel] = (hash(tuple(raw)), vals, len(raw))
        rs, near, scores, div = sorted(info), [], {}, []
        for i, x in enumerate(rs):
            for y in rs[i + 1:]:
                sj, mj = jaccard(info[x][1], info[y][1])
                scores[x, y] = (round(sj, 2), round(mj, 2))
                if sj >= 0.8 and mj >= 0.7:
                    near.append((x, y))
                elif mj >= 0.5:
                    div.append((x, y))
        member = {}
        for c in clusters(rs, near):
            same = len({info[f][0] for f in c}) == 1
            vals = [scores[x, y] for x, y in near if x in c]
            items.append({"kind": "identical" if same else "near-identical", "files": c,
                          "size": max(info[f][2] for f in c), "set": min(v[0] for v in vals),
                          "multiset": min(v[1] for v in vals)})
            member.update((f, c[0]) for f in c)
        for x, y in div:
            if member.get(x, x) != member.get(y, y):
                sj, mj = scores[x, y]
                items.append({"kind": "diverged", "files": [x, y], "size": min(info[x][2], info[y][2]),
                              "set": sj, "multiset": mj})
    return items


def _exe(folder, name):
    for cand in (folder / f"{name}.exe", folder / name):
        if cand.is_file():
            return [str(cand)]
    if (folder / f"{name}.dll").is_file():
        return ["dotnet", str(folder / f"{name}.dll")]
    raise SystemExit(f"--near-dup: {name} not found in {folder}")


def near_dup_external(ctx):
    b = Path(ctx.a.near_dup)
    if (b / "bin").is_dir():
        b = b / "bin"
    tok, det = _exe(b / "lex-tokenizer", "LexTokenizer"), _exe(b / "detector", "DuplicateCodeDetector")
    tmp = tempfile.mkdtemp(prefix="arch_scan_")  # outside the scanned folder
    try:
        env = dict(os.environ, DOTNET_SYSTEM_GLOBALIZATION_INVARIANT="1")
        tokdir, prefix = os.path.join(tmp, "tok"), os.path.join(tmp, "dups")
        os.mkdir(tokdir)
        for cmd in (tok + [str(ctx.root), tokdir, "false"], det + [f"--dir={tokdir}", prefix]):
            r = subprocess.run(cmd, capture_output=True, env=env)
            if r.returncode:
                raise SystemExit(f"{cmd[0]} failed: {r.stderr.decode('utf-8', 'replace')[-500:]}")
        with open(prefix + ".log", encoding="utf-8", errors="replace") as f:
            rows = f.read().splitlines()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    pairs = {}
    for row in rows:
        parts = row.split(",")
        if len(parts) != 4:
            continue  # a path with a comma; the detector does not quote
        x, y = (p.replace("\\", "/").strip() for p in parts[:2])
        if not (ctx.exc(x) or ctx.exc(y)):
            pairs[tuple(sorted((x, y)))] = (round(float(parts[3]), 2), round(float(parts[2]), 2))
    items = []
    for c in clusters(sorted({f for p in pairs for f in p}), pairs):
        vals = [v for p, v in pairs.items() if p[0] in c]
        size = max(len((read(ctx.root / f) or "").splitlines()) for f in c)
        kind = "identical" if all(v == (1.0, 1.0) for v in vals) else "near-identical"
        items.append({"kind": kind, "files": c, "size": size, "set": min(v[0] for v in vals),
                      "multiset": min(v[1] for v in vals)})
    return items

# ---------------------------------------------------------------- git history


def project_dirs(repo):
    out = git(repo, "ls-files", "--", "*.csproj")
    return sorted({posixpath.dirname(p) for p in out.splitlines() if p}, key=len, reverse=True)


def project_of(path, pdirs):
    for d in pdirs:
        if d and path.startswith(d + "/"):
            return d
    return path.split("/", 1)[0] if "/" in path else "(root)"


def norm_line(s):
    s = re.sub(r"\s+", "", s)
    return s if len(s) >= 4 and re.search(r"\w", s) else None


def cmd_growth(ctx):
    exc, pdirs = ctx.exc, project_dirs(ctx.repo)
    out = git(ctx.repo, "log", "--no-merges", "-p", "-U0", "-M", "--no-color", "--no-ext-diff",
              "--no-textconv", "--format=%x00%H%x09%s", ctx.rng)
    proj = defaultdict(lambda: {"added": 0, "deleted": 0, "commits": set()})
    new_files, gone, commits = {}, set(), []
    for chunk in out.split("\0")[1:]:
        head, _, body = chunk.partition("\n")
        sha, _, subject = head.partition("\t")
        adds, dels, renames, n_added = Counter(), Counter(), 0, 0
        cur, is_new, in_hunk = None, False, False
        for line in body.splitlines():
            if line.startswith("diff --git"):
                cur, is_new, in_hunk = None, False, False
            elif not in_hunk:
                if line.startswith("new file mode"):
                    is_new = True
                elif line.startswith("deleted file mode"):
                    is_new = None
                elif line.startswith("rename to "):
                    renames += 1
                elif line.startswith(("--- a/", "+++ b/")):
                    cur = line[6:].rstrip("\t")
                elif line.startswith("@@"):
                    in_hunk = True
                    if cur and (exc(cur) or os.path.splitext(cur)[1].lower() not in SOURCE_EXT):
                        cur = None
                    if cur and is_new is None:
                        gone.add(cur)
            elif cur and line[:1] in ("+", "-"):
                p, n = proj[project_of(cur, pdirs)], norm_line(line[1:])
                p["commits"].add(sha)
                if line[0] == "+":
                    p["added"] += 1
                    if n:
                        n_added += 1
                        adds[n] += 1
                    if is_new:
                        new_files[cur] = (new_files.get(cur, (0, ""))[0] + 1, sha)
                else:
                    p["deleted"] += 1
                    if n:
                        dels[n] += 1
        moved = sum(min(c, dels[x]) for x, c in adds.items())
        commits.append({"commit": sha[:10], "subject": subject[:60], "added": n_added, "moved": moved,
                        "moved_share": round(moved / n_added, 2) if n_added else 0.0, "renames": renames})
    pitems = sorted(({"project": k, "commits": len(v["commits"]), "added": v["added"], "deleted": v["deleted"],
                      "net": v["added"] - v["deleted"]} for k, v in proj.items()),
                    key=lambda i: (-i["added"], i["project"]))
    nitems = sorted(({"file": f, "added": n, "commit": s[:10]} for f, (n, s) in new_files.items()
                     if f not in gone), key=lambda i: (-i["added"], i["file"]))
    total_add, total_moved = sum(c["added"] for c in commits), sum(c["moved"] for c in commits)
    share = round(total_moved / total_add, 2) if total_add else 0.0
    citems = sorted(commits, key=lambda c: (-c["added"], c["commit"]))
    return [
        section("growth_projects", f"Growth by project ({ctx.rng})", pitems,
                ["project", "commits", "added", "deleted", "net"],
                lambda i: [i["project"], i["commits"], i["added"], i["deleted"], i["net"]],
                "Source files only (" + " ".join(sorted(SOURCE_EXT)) + "), merges skipped; project = folder of "
                "the nearest .csproj, else the first path segment."),
        section("growth_new_files", "Largest new files", nitems, ["file", "lines", "commit"],
                lambda i: [i["file"], i["added"], i["commit"]]),
        section("growth_moved", "Moved vs new lines per commit", citems,
                ["commit", "subject", "added", "moved", "moved share", "renames"],
                lambda c: [c["commit"], c["subject"], c["added"], c["moved"], c["moved_share"], c["renames"]],
                f"{len(commits)} commits; {total_add} non-trivial added lines, {total_moved} moved "
                f"(added text also deleted in the same commit, whitespace ignored): moved share {share}."),
    ]


def is_test_pair(a, b):
    sa, sb = (p.rsplit("/", 1)[-1].rsplit(".", 1)[0].lower() for p in (a, b))
    return any(x == y + suf for x, y in ((sa, sb), (sb, sa)) for suf in ("tests", "test", ".test", ".spec"))


def cmd_history(ctx):
    args = ["log", "--no-merges", "--name-only", "--no-renames", "--format=%x00%H"]
    if ctx.a.since:
        args.append(f"--since={ctx.a.since}")
    out = git(ctx.repo, *args)
    top = Path(os.path.realpath(git(ctx.repo, "rev-parse", "--show-toplevel").strip()))
    pdirs, changes, sizes, coupled = project_dirs(ctx.repo), Counter(), {}, Counter()
    for chunk in out.split("\0")[1:]:
        files = []
        for p in chunk.splitlines()[1:]:
            if p and os.path.splitext(p)[1].lower() in SOURCE_EXT and not ctx.exc(p):
                if p not in sizes:
                    text = read(top / p)
                    sizes[p] = len(text.splitlines()) if text is not None else 0
                if sizes[p]:
                    files.append(p)
        files = sorted(set(files))
        changes.update(files)
        if len(files) <= 50:  # bulk commits (renames, reformatting) say nothing about coupling
            for i, x in enumerate(files):
                for y in files[i + 1:]:
                    if project_of(x, pdirs) != project_of(y, pdirs) and not is_test_pair(x, y):
                        coupled[x, y] += 1
    hot = sorted(({"file": f, "changes": n, "lines": sizes[f], "score": n * sizes[f]} for f, n in changes.items()),
                 key=lambda i: (-i["score"], i["file"]))
    pairs = []
    for (x, y), n in coupled.items():
        degree = n / (changes[x] + changes[y] - n)
        if n >= 5 and degree >= 0.2:
            pairs.append({"a": x, "b": y, "shared": n, "degree": round(degree, 2),
                          "projects": [project_of(x, pdirs), project_of(y, pdirs)]})
    pairs.sort(key=lambda i: (-i["degree"], -i["shared"], i["a"], i["b"]))
    since = f" since {ctx.a.since}" if ctx.a.since else ""
    return [
        section("hotspots", f"Hotspots (changes x current lines{since})", hot,
                ["file", "changes", "lines", "score"], lambda i: [i["file"], i["changes"], i["lines"], i["score"]]),
        section("coupling", "Change coupling across projects", pairs, ["file A", "file B", "shared commits", "degree"],
                lambda i: [i["a"], i["b"], i["shared"], i["degree"]],
                "Pairs in different projects changed together in >= 20% of the commits touching either "
                "(>= 5 shared); commits with > 50 files and file/own-test pairs ignored."),
    ]

# ---------------------------------------------------------------- structure

PROJREF_RE = re.compile(r'<ProjectReference\s+Include\s*=\s*"([^"]+)"', re.I)
NS_RE = re.compile(r"^\s*namespace\s+([\w.]+)", re.M)
USING_RE = re.compile(r"^\s*(?:global\s+)?using\s+(?:static\s+)?(?:\w+\s*=\s*)?([A-Za-z_][\w.]*)\s*;", re.M)


def sccs(graph):
    """Strongly connected components with more than one node, or with a self-loop (Tarjan)."""
    sys.setrecursionlimit(max(10000, sys.getrecursionlimit()))
    idx, low, on, stack, out = {}, {}, set(), [], []

    def visit(v):
        idx[v] = low[v] = len(idx)
        stack.append(v)
        on.add(v)
        for w in sorted(graph.get(v, ())):
            if w not in idx:
                visit(w)
                low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], idx[w])
        if low[v] == idx[v]:
            comp = []
            while True:
                w = stack.pop()
                on.discard(w)
                comp.append(w)
                if w == v:
                    break
            if len(comp) > 1 or v in graph.get(v, ()):
                out.append(sorted(comp))
    for v in sorted(graph):
        if v not in idx:
            visit(v)
    return out


def nearest_project(rel, pdirs):
    d = posixpath.dirname(rel)
    while True:
        if d in pdirs:
            return d
        if not d:
            return None
        d = posixpath.dirname(d)


def cmd_structure(ctx):
    root, rules = ctx.root, {"forbidden": []}
    if ctx.a.rules:
        with open(ctx.a.rules, encoding="utf-8") as f:
            rules = json.load(f)
    projs = walk(root, ctx.exc, {".csproj"})
    lower = {p.lower(): p for p in projs}
    name = {p: posixpath.basename(p)[:-7] for p in projs}
    graph = {p: set() for p in projs}
    for p in projs:
        for inc in PROJREF_RE.findall(read(root / p) or ""):
            t = posixpath.normpath(posixpath.join(posixpath.dirname(p), inc.replace("\\", "/")))
            graph[p].add(lower.get(t.lower(), t))
    dup = {n for n, c in Counter(name.values()).items() if c > 1}
    nm = lambda p: (p if name[p] in dup else name[p]) if p in name else posixpath.basename(p)  # noqa: E731
    cyc = [{"projects": [nm(p) for p in c], "paths": c} for c in sccs(graph)]

    def matches(glob, p):
        return any(fnmatch.fnmatchcase(s.lower(), glob.lower()) for s in (nm(p), p))
    viol = []
    for p in sorted(graph):
        for t in sorted(graph[p]):
            for r in rules.get("forbidden", []):
                if matches(r["from"], p) and matches(r["to"], t):
                    viol.append({"kind": "ProjectReference", "from": nm(p), "to": nm(t), "count": 1,
                                 "example": p, "rule": f"{r['from']} -> {r['to']}"})
    pdirs = {posixpath.dirname(p): p for p in projs}
    cs = {r: t for r, t in ctx.sources().items() if r.endswith(".cs")}
    owner, mism, file_ns = defaultdict(Counter), defaultdict(lambda: {"checked": 0, "examples": []}), {}
    for rel, text in cs.items():
        pd = nearest_project(rel, pdirs)
        m = NS_RE.search(text)
        if pd is None or not m:
            continue
        ns, proj = m.group(1), pdirs[pd]
        owner[ns][proj] += 1
        file_ns[rel] = proj
        folder = posixpath.dirname(rel)[len(pd) + 1 if pd else 0:]
        if folder:
            fn = re.sub(r"[^a-z0-9.]", "", folder.replace("/", ".").lower())
            nn = re.sub(r"[^a-z0-9.]", "", ns.lower())
            mism[proj]["checked"] += 1
            if not (nn == fn or nn.endswith("." + fn)):
                mism[proj]["examples"].append(f"{rel} ({ns})")
    if rules.get("forbidden"):
        owners = {ns: c.most_common(1)[0][0] for ns, c in owner.items()}
        uses = defaultdict(list)
        for rel, proj in sorted(file_ns.items()):
            text = cs[rel]
            for m in USING_RE.finditer(text):
                parts = m.group(1).split(".")
                tgt = next((owners[".".join(parts[:i])] for i in range(len(parts), 0, -1)
                            if ".".join(parts[:i]) in owners), None)
                if tgt and tgt != proj:
                    uses[proj, tgt].append(f"{rel}:{line_at(text, m.start())}")
        for (p, t), where in sorted(uses.items()):
            for r in rules["forbidden"]:
                if matches(r["from"], p) and matches(r["to"], t):
                    viol.append({"kind": "using (candidate)", "from": nm(p), "to": nm(t), "count": len(where),
                                 "example": where[0], "rule": f"{r['from']} -> {r['to']}"})
    mitems = sorted(({"project": nm(p), "checked": v["checked"], "mismatched": len(v["examples"]),
                      "examples": v["examples"][:5]} for p, v in mism.items() if v["examples"]),
                    key=lambda i: (-i["mismatched"], i["project"]))
    edges = sum(len(v) for v in graph.values())
    return [
        section("cycles", "Project reference cycles", cyc, ["projects"], lambda c: [" -> ".join(c["projects"])],
                f"{len(projs)} projects, {edges} ProjectReference edges."),
        section("violations", "Forbidden references", viol, ["kind", "from", "to", "count", "example", "rule"],
                lambda v: [v["kind"], v["from"], v["to"], v["count"], v["example"], v["rule"]],
                "" if ctx.a.rules else "No --rules file given."),
        section("namespaces", "Namespace does not match folder", mitems,
                ["project", "mismatched", "checked", "examples"],
                lambda i: [i["project"], i["mismatched"], i["checked"], short_list(i["examples"], 3)]),
    ]

# ---------------------------------------------------------------- smells

TYPE_RE = re.compile(
    r"\b(class|interface|struct|record)\s+(?:(?:class|struct)\s+)?(@?[A-Za-z_]\w*)\s*"
    r"(<(?:[^<>{};]|<[^<>{};]*>)*>)?\s*(\((?:[^()]|\([^()]*\))*\))?\s*(?::\s*([^{;]*?))?\s*(?=\{|;|\bwhere\b)")
METHOD_RE = re.compile(
    r"(?m)^[ \t]*(?:\[[^\]\n]*\]\s*)*(?P<mods>(?:(?:public|private|protected|internal|static|virtual|override|"
    r"async|sealed|extern|unsafe|new|partial)\s+)+)(?P<ret>[\w<>\[\],.?() ]+?)\s+(?P<name>\w+)\s*"
    r"(?:<[^<>()]*(?:<[^<>()]*>[^<>()]*)*>)?\s*\((?P<params>[^()]*(?:\([^()]*\)[^()]*)*)\)\s*"
    r"(?:where\s[^{;=]*)?(?P<body>\{|=>|;)")
DELEG_RE = re.compile(r"(?:return\s+)?(?:await\s+)?(this\.)?([A-Za-z_]\w*)(?:\??\.\w+)*\??\.\w+\s*(?:<[^()]*>)?\s*"
                      r"\(.*\)(?:\s*\.ConfigureAwait\s*\([^()]*\))?", re.S)
MOCK_RE = re.compile(r"(?:\bMock|Substitute\.For|A\.Fake|Mock\.Of)\s*<\s*(?:[\w]+\.)*(\w+)")
DI_RE = re.compile(r"\.(?:Try)?Add(?:Scoped|Transient|Singleton)\s*<\s*(?:[\w]+\.)*(\w+)"
                   r"|\.As\s*<\s*(?:[\w]+\.)*(\w+)|\bBind\s*<\s*(?:[\w]+\.)*(\w+)")
SMELL_SUFFIX_RE = re.compile(r"(Helpers?|Manager|Factory|Builder|Provider|Utils?|Utility|Utilities)$")


def split_bases(s):
    out, depth, cur = [], 0, []
    for ch in s or "":
        depth += (ch in "<(") - (ch in ">)")
        if ch == "," and depth == 0:
            out.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    out.append("".join(cur))
    return [m.group(1).rsplit(".", 1)[-1] for m in (re.match(r"\s*(?:global::)?([\w.]+)", b) for b in out) if m]


def brace_pairs(code):
    pairs, parent, stack = {}, {}, []
    for m in re.finditer(r"[{}]", code):
        if m.group() == "{":
            parent[m.start()] = stack[-1] if stack else -1
            stack.append(m.start())
        elif stack:
            pairs[stack.pop()] = m.start()
    return pairs, parent


def single_statement(code, m, pairs):
    if m.group("body") == "{":
        close = pairs.get(m.end() - 1)
        inner = code[m.end():close] if close else "{"
        if "{" in inner:
            return None
        parts = [s for s in inner.split(";") if s.strip()]
        return parts[0].strip() if len(parts) == 1 else None
    expr = code[m.end():code.find(";", m.end())]
    return None if "{" in expr else expr.strip()


def class_methods(code, t, pairs, parent, opens):
    """(bodied methods, delegations, receivers) for members declared directly in type t."""
    o, c = t["body"]
    n, deleg, recv = 0, 0, Counter()
    for m in METHOD_RE.finditer(code, o + 1, c):
        if m.group("body") == ";":
            continue
        i = bisect.bisect_right(opens, m.start()) - 1
        enc = opens[i] if i >= 0 else -1
        while enc != -1 and pairs.get(enc, 1 << 60) < m.start():
            enc = parent[enc]
        if enc != o:
            continue
        n += 1
        stmt = single_statement(code, m, pairs)
        d = DELEG_RE.fullmatch(stmt) if stmt else None
        if d:
            params = {re.findall(r"\w+", p.split("=")[0])[-1] for p in m.group("params").split(",")
                      if re.findall(r"\w+", p.split("=")[0])}
            r = d.group(2)
            if r not in KEYWORDS and r not in params and (d.group(1) or r[0] == "_" or r[0].islower()):
                deleg += 1
                recv[r] += 1
    return n, deleg, recv


def cmd_smells(ctx):
    cs = {r: t for r, t in ctx.sources().items() if r.endswith(".cs")}
    changed = ctx.changed_files() if ctx.rng else None
    types, mocked, di, middle = [], set(), {}, []
    for rel, text in sorted(cs.items()):
        mocked.update(MOCK_RE.findall(text))
        for m in DI_RE.finditer(text):
            di.setdefault(next(g for g in m.groups() if g), f"{rel}:{line_at(text, m.start())}")
        code = blank(text)
        pairs, parent = brace_pairs(code)
        opens = sorted(parent)
        for m in TYPE_RE.finditer(code):
            if m.group(2) in KEYWORDS:
                continue
            nxt = re.compile(r"[{;]").search(code, m.end())
            body = (nxt.start(), pairs[nxt.start()]) if nxt and nxt.group() == "{" and nxt.start() in pairs else None
            lstart = code.rfind("\n", 0, m.start()) + 1
            t = {"kind": m.group(1), "name": m.group(2).lstrip("@"), "file": rel, "line": line_at(code, m.start()),
                 "bases": split_bases(m.group(5)), "abstract": "abstract" in code[lstart:m.start()],
                 "test": is_test(rel), "body": body}
            types.append(t)
            if t["kind"] in ("class", "record") and body and not t["test"]:
                n, d, recv = class_methods(code, t, pairs, parent, opens)
                if n >= 3 and d * 2 >= n:
                    middle.append({"class": t["name"], "file": rel, "line": t["line"], "methods": n,
                                   "delegating": d, "targets": [r for r, _ in recv.most_common(2)]})
    keep = (lambda *files: changed is None or any(f in changed for f in files))
    ifaces, cls = {}, {}
    for t in types:
        (ifaces if t["kind"] == "interface" else cls).setdefault(t["name"], t)
    impls, subs = defaultdict(dict), defaultdict(dict)
    for t in types:
        if t["kind"] == "interface":
            continue
        for b in t["bases"]:
            if b in ifaces:
                impls[b].setdefault(t["name"], t)
        if t["bases"] and t["bases"][0] in cls and t["bases"][0] not in ifaces and t["bases"][0] != t["name"] \
                and cls[t["bases"][0]]["kind"] != "struct":
            subs[t["bases"][0]].setdefault(t["name"], t)
    one = []
    for name, i in sorted(ifaces.items()):
        if i["test"] or len(impls[name]) != 1 or name in mocked:
            continue
        (impl,) = impls[name].values()
        if keep(i["file"], impl["file"]):
            one.append({"interface": name, "at": f"{i['file']}:{i['line']}", "implementation": impl["name"],
                        "impl_at": f"{impl['file']}:{impl['line']}", "di_registration": di.get(name, "")})
    single = []
    for name, children in sorted(subs.items()):
        p = cls[name]
        if len(children) == 1 and not p["test"]:
            (c,) = children.values()
            if keep(p["file"], c["file"]):
                single.append({"base": name, "abstract": p["abstract"], "at": f"{p['file']}:{p['line']}",
                               "subclass": c["name"], "sub_at": f"{c['file']}:{c['line']}"})
    middle = [m for m in middle if keep(m["file"])]
    middle.sort(key=lambda m: (-m["delegating"] / m["methods"], -m["methods"], m["file"]))
    folders = defaultdict(Counter)
    for t in types:
        s = SMELL_SUFFIX_RE.search(t["name"])
        if s and t["kind"] != "interface" and not t["test"] and keep(t["file"]):
            folders[posixpath.dirname(t["file"]) or "."][s.group(1).rstrip("s") if s.group(1) != "Utilities"
                                                         else "Utility"] += 1
    names = sorted(({"folder": f, "total": sum(c.values()), "by_suffix": dict(sorted(c.items()))}
                    for f, c in folders.items()), key=lambda i: (-i["total"], i["folder"]))
    scope = f" (files changed in {ctx.rng})" if changed is not None else ""
    return [
        section("one_impl_interfaces", f"Interfaces with one implementation{scope}", one,
                ["interface", "declared", "implementation", "DI registration"],
                lambda i: [i["interface"], i["at"], f"{i['implementation']} ({i['impl_at']})",
                           i["di_registration"] or "-"],
                "Excludes interfaces used in Mock<>, Substitute.For<>, A.Fake<>, Mock.Of<>; test types excluded."),
        section("pass_through", f"Pass-through classes (>= 50% single-call delegations){scope}", middle,
                ["class", "at", "methods", "delegating", "targets"],
                lambda m: [m["class"], f"{m['file']}:{m['line']}", m["methods"], m["delegating"],
                           ", ".join(m["targets"])]),
        section("single_subclass", f"Base classes with one subclass{scope}", single,
                ["base", "abstract", "declared", "subclass"],
                lambda s: [s["base"], "yes" if s["abstract"] else "no", s["at"], f"{s['subclass']} ({s['sub_at']})"]),
        section("naming", f"Helper/Manager/Factory/Builder/Provider/Util types per folder{scope}", names,
                ["folder", "total", "by suffix"],
                lambda i: [i["folder"], i["total"], ", ".join(f"{k} {v}" for k, v in i["by_suffix"].items())]),
    ]

# ---------------------------------------------------------------- main


def cmd_all(ctx):
    out = cmd_clones(ctx) + cmd_files(ctx) + cmd_structure(ctx) + cmd_smells(ctx)
    if ctx.rng:
        out += cmd_growth(ctx)
    if ctx.repo:
        out += cmd_history(ctx)
    return out


COMMANDS = {"clones": cmd_clones, "files": cmd_files, "growth": cmd_growth, "history": cmd_history,
            "structure": cmd_structure, "smells": cmd_smells, "all": cmd_all}


def build_parser():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", help="machine-readable output")
    common.add_argument("--top", type=int, default=30, help="rows per section (default 30)")
    common.add_argument("--exclude", action="append", default=[], metavar="GLOB", help="extra exclusion")
    common.add_argument("--no-default-excludes", action="store_true")
    p = argparse.ArgumentParser(prog="arch_scan.py", description="Deterministic architecture candidate scanner.",
                                epilog="See the module docstring for details.")
    sub = p.add_subparsers(dest="cmd", required=True)
    spec = {"clones": "root repo range clone", "files": "root neardup", "growth": "repo! range!",
            "history": "repo! since", "structure": "root rules", "smells": "root repo range",
            "all": "root repo range since rules clone"}
    for cmd, opts in spec.items():
        s = sub.add_parser(cmd, parents=[common])
        opts = opts.split()
        if "root" in opts:
            s.add_argument("--root", required=True, help="folder to scan")
        for o in ("repo", "range"):
            if o in opts or o + "!" in opts:
                s.add_argument(f"--{o}", required=o + "!" in opts,
                               help="git repository" if o == "repo" else "BASE..HEAD")
        if "since" in opts:
            s.add_argument("--since", help="git date, e.g. 2025-01-01")
        if "rules" in opts:
            s.add_argument("--rules", help='JSON: {"forbidden": [{"from": "glob", "to": "glob"}]}')
        if "neardup" in opts:
            s.add_argument("--near-dup", metavar="BIN", help="near-duplicate-code-detector bin folder")
        if "clone" in opts:
            s.add_argument("--min-tokens", type=int, default=60)
            s.add_argument("--min-lines", type=int, default=8)
    return p


def main(argv=None):
    a = build_parser().parse_args(argv)
    if getattr(a, "range", None) and not getattr(a, "repo", None):
        raise SystemExit("--range needs --repo")
    if a.cmd == "all":
        a.near_dup = None
    t0 = time.perf_counter()
    sections = COMMANDS[a.cmd](Ctx(a))
    sys.stdout.write((render_json(a.cmd, sections, a.top) if a.json else render_md(sections, a.top)) + "\n")
    print(f"arch_scan {a.cmd}: {time.perf_counter() - t0:.1f}s", file=sys.stderr)
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    sys.exit(main())
