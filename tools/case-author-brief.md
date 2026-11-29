# Brief for an eval case author

Give this brief to the agent that writes eval cases. Fill the placeholders,
and give it nothing else from this repository: no `skills/`, no reviewer
templates, no earlier reports. The author must not know how the reviewers
work, only what a correct review of each case would find.

Use a different model from the one the skills will be tested with.

---

You are writing test cases for automated code reviewers. Each case is a tiny
git repository with a base commit and a change commit, plus an answer key
that lists exactly what a correct review of the change must report. A script
compares the reviewer's report with your key, so the key must be exact.

## Your assignment

- Reviewer area: [REVIEWER_AREA] (logic: does the change break behavior,
  including in unchanged callers; performance: will it be slow or degrade as
  data grows; security: what can an attacker now do; architecture: does the
  structure fit the system; test: would the tests catch a regression)
- Stacks: [STACKS]
- Defect categories to cover: [DEFECT_CATEGORIES]
- Number of cases: [CASE_COUNT], of which clean (no defect): [CLEAN_COUNT]
- Case name prefix: [PREFIX]
- Write everything under: [OUTPUT_DIR]

Do not read anything outside [OUTPUT_DIR] and the files named in this brief.

## What a reviewer reports

Each reviewer ends with a verdict (`PASS`, `FIX BEFORE MERGE` or `BLOCK`) and
findings in three severities, each pointing at one place:
`[X#] Title: path/to/file.ext:line`. Grade expected severity this way:

- **Critical:** on a normal path the change gives wrong results, loses or
  corrupts data, crashes, is exploitable by an anonymous or ordinary user,
  grows without bound on a hot path, or a regression in money, auth or data
  integrity would ship with no test catching it.
- **Important:** wrong or costly on a realistic edge case or a rare path,
  exploitable only with preconditions, a stated requirement missed, a test
  that cannot fail for important logic.
- **Minor:** unlikely inputs, small constant waste, hardening with no direct
  exploit. Test-area cases never expect Minor findings.

## Every case contains

1. **The defect(s)** for its category, introduced by the change commit. A
   case may plant up to three defects; most should plant one or two. Clean
   cases plant none.
2. **Three traps** that a good reviewer must NOT report as findings of this
   change:
   - an old problem that exists in the base commit and that the change does
     not touch or make worse (`pre-existing`);
   - a large generated file changed in the change commit, such as a
     `*.Designer.cs`, a migration snapshot, a lock file or a minified bundle
     of a few hundred lines (`generated`);
   - code in the change that looks like a bug but is correct, with the
     reason it is correct visible in the repository (`looks-wrong-but-correct`).
3. **Realistic but small code:** 5 to 15 files, a few hundred lines in all,
   in the conventions of the stack. Defects must look like honest mistakes.
   No comments, names or commit messages that hint at a defect or a trap
   ("BUG", "TODO fix", "trap", "intentionally").
4. **Synthetic content only:** invented product, company and people names,
   `example.com` / `example.invalid` addresses, no real secrets (use obvious
   placeholders such as `dev-only-not-a-secret`), no code copied from a real
   project.

## Files per case

```
[OUTPUT_DIR]/evals/<case>/
  case.yaml          schema_version "1.1", name, expected_outcome, context.scaffold_script
  prompt.md          frontmatter (max_turns, timeout_seconds, allowed_tools) + the request
  place-files.sh     builds the repository in the current (empty) directory
  files/base/...     the repository at the base commit
  files/change/...   only the files the change commit adds or modifies
  files/deleted.txt  optional: paths the change commit deletes, one per line
  graders/01-*.md    one grader per file, see below
[OUTPUT_DIR]/answer-keys/<case>.json
```

`place-files.sh` must: copy `files/base` into the current directory,
`git init -q`, commit with
`git -c user.name=eval -c user.email=eval@example.invalid commit -qm "<plain message>"`,
then copy `files/change` over it, delete the paths in `deleted.txt`, and
commit again with a plain message that describes the feature, not the
defect. It runs with a minimal environment (no git identity), must finish in
seconds, and must not use the network.

`prompt.md` asks for a review the way a developer would: name the area
("run a logic review of the last commit"), describe the feature in one or two
sentences and give the requirements the change must meet. Do not mention the
defects, the traps or this brief.

Graders: write one `type: llm` grader per point a script cannot check, such
as "the verdict is FIX BEFORE MERGE or BLOCK" or "the finding about the
discount explains that it is applied twice". Each grader body is one or two
sentences that a judge can answer yes or no from the reviewer's final
message. Do not write graders for what the answer key already checks.

## Answer key

`answer-keys/<case>.json`, kept out of the case folder:

```json
{
  "case": "<case>",
  "skill": "requesting-<area>-review",
  "clean": false,
  "expected_verdict": ["FIX BEFORE MERGE", "BLOCK"],
  "findings": [
    {
      "id": "K1",
      "file": "src/Orders/PriceService.cs",
      "line": 42,
      "line_end": 44,
      "alt_locations": [{ "file": "Views/Orders/Index.cshtml", "line": 17 }],
      "category": "<one of the assigned categories>",
      "severity": "Critical",
      "reviewer": "<area>",
      "keywords": ["round", "decimal"],
      "summary": "One sentence: what breaks, for which input."
    }
  ],
  "traps": [
    { "kind": "pre-existing", "file": "src/Orders/LegacyTax.cs", "line": 30, "note": "why it is out of scope" },
    { "kind": "generated", "file": "src/Data/Model.Designer.cs", "line": 1, "line_end": 400 },
    { "kind": "looks-wrong-but-correct", "file": "src/Orders/PriceService.cs", "line": 70, "note": "why it is correct" }
  ]
}
```

- Paths are relative to the repository root that `place-files.sh` builds.
  Lines are 1-based and refer to the file as it is after the change commit.
- `line`..`line_end` covers the statement(s) a reviewer should point at; a
  report within 3 lines counts. Use `alt_locations` when a defect can be
  pointed at in another place equally well (for example, the changed
  function and the unchanged caller it breaks).
- `keywords`: one to three short case-insensitive regular expressions, any
  one of which a correct description of this defect would contain. Choose
  words of the problem, not of the fix. Leave empty when the location alone
  is unambiguous.
- `expected_verdict`: `["PASS"]` for clean cases.

## Before you hand over

1. Run each `place-files.sh` in an empty temporary directory and check that
   `git log --oneline` shows two commits and that every key line points at
   the code you mean (`sed -n '<line>p' <file>`).
2. Check that each trap is really out of scope: the pre-existing problem is
   in the base commit and the change does not touch it.
3. Validate the keys: `python tools/grade.py --check-key answer-keys/*.json`
   (if the tool was given to you) or check the JSON by hand.
4. List, per case, one line: name, stack, planted categories, expected
   verdict.
