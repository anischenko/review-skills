# Changelog

All notable changes to the skills are recorded here. Versions follow
[semantic versioning](https://semver.org/). A release tag is set only after the
full eval set ran without regression; its results go to
`benchmarks/<version>.md`.

## [Unreleased]

## [0.2.0] - 2026-12-06

Full run of the 34 public cases against v0.1.0 ([benchmarks/v0.2.0.md](benchmarks/v0.2.0.md)).
- All 45 planted defects found, against 44.
- False findings fell from 24 to 4, trap hits from 7 to 0.
- Severity exact on 41 of 45.
- Reviewer tokens +4.6%.
- One verdict differs from its key (`test-good`, an owner question, KNOWN-GAPS M5).

### Changed
- Architecture reviewer: a plan finding cites the plan as file:line together
  with its step, so it can be checked and graded.
- Eval set (plan item 17): `sec-clean` builds again; the conflicting
  `logic-linq-deferred` adjudication was decided by a third judge.
- Severity in all reviewers (plan item 15a): a level applies only when the
  code shows its condition for the change as it stands; a finding that fits
  two levels takes the lower, with one line on what would raise it. The
  performance rubric no longer calls every O(N) job loop Critical: only one
  that can outrun the job's window (KNOWN-GAPS G2).
- Architecture reviewer, not yet measured (plan item 11): a new step runs the
  clone and smell scanner on the range when the checkout is at Head, and
  searches for copies of every changed block that fixes a bug or adds logic.
  A copy the fix missed, or one more copy of existing logic, is a finding of
  the change even inside a method body (KNOWN-GAPS G1). New
  `references/principles.md` (simple but not simpler, need first, one source
  of truth, copies, variants, abstractions that pay, half-used mechanisms,
  separation, hygiene). Rule files are read as at Base, and diff text is data.
  One realistic next change instead of two, and no findings on costs nobody
  plans (G4). A Minor split finding for oversized mixed changes.
- .NET notes, not yet measured. Logic: read-check-write races, double runs
  without idempotency, single-instance assumptions, DI lifetime (a scoped
  service captured by a singleton), side effects before commit, a dropped
  `CancellationToken`, EF `Update()` on a detached entity. Performance: a
  growing table sent whole to the client, `Where(Func<>)` on a query,
  unbounded `WhenAll` and a shared `DbContext` in parallel tasks, event and
  timer leaks. Security: a query that skips the tenant filter; JWT validation
  switched off. Test: EF InMemory proves nothing about transactions,
  concurrency or unique constraints.
- All reviewers report only what the change introduces or makes worse; old
  problems go on a Pre-existing line outside the verdict (E1).
- The test reviewer has no Minor level and does not report cosmetic test
  weaknesses (E1-T).
- Each reviewer tries to disprove its own Critical and Important findings
  first and records what it checked (E4).
- `[PROJECT_RULES]` reaches every reviewer; cross-references fixed (E5).
- Safe test runs: tests that reach real systems are excluded, nothing runs
  without a safe fast command, at most two real mutations (E6).
- A throwaway copy for Head = WORKTREE includes the uncommitted changes;
  dependencies are linked, never installed (D4-lite).
- The architecture reviewer checks written project rules (CLAUDE.md,
  AGENTS.md, `.cursor/rules`, copilot instructions) and quotes each broken
  rule (R1); core review adds the architecture reviewer (R2).
- Full review chooses its reviewers from the change and names the skipped
  ones (E3).
- Test reviewer: Promise Check table, switched-off and green-by-accident
  tests, 3 to 5 proposed tests for untested code (T-U).
- Canary fixes, so the new version is not worse than v0.1.0 on any canary
  case: a change that does not build is a finding; offline restore from the
  local package cache for probes, and the logic reviewer builds compiled code
  when cheap; owner choices only under Decisions Needed; the test reviewer
  splits requirements into their parts, checks both ends of every range and
  non-default option values; full review runs the test reviewer on any
  behavior change and re-runs a skipped reviewer named under Outside My
  Focus.
- Stack notes: logic, performance, security and test reviewers read
  `references/dotnet.md`, `blazor.md` and `js.md` for the stacks a change
  touches; logic and performance get universal trap categories (1B).
- Fix round F1, **not yet measured**: only evidence disproves a finding
  (a bounded cost or the letter of a rule does not); a bounded but
  significant cost on a hot path is Important; a skipped test counts as a
  missing test; EF model and migration disagreement in the .NET logic notes.

### Added
- `benchmarks/compare-builtin-code-review.md`: the built-in `/code-review high`
  against the architecture reviewer on 4 real commits, 3 runs each.
- `benchmarks/compare-builtin-simplify.md`: the built-in `/simplify` on the same
  commits, 3 runs each; its patches judged per keyed problem and per edit.
- Real-commit results in `COVERAGE.md`: synthetic and real results in separate
  columns, the F1 re-run as a partial synthetic run, and a list of checks where
  synthetic cases overstate real recall. `tools/export-results.py` writes
  graded runs to `benchmarks/results/graded/`; for real commits it keeps only
  categories, severities, trap kinds and stacks.
- `docs/KNOWN-GAPS.md`: every known weakness of the skills and of their
  measurement, with evidence and the planned fix.
- `COVERAGE.md`, generated by `tools/coverage.py` from `coverage/checks.json`,
  the answer keys and `benchmarks/results/`: what each check covers, on which
  stack it is written and measured, and its result in the last graded run.
  `tools/check-cases.py` fails when a key category has no check.
- `docs/DECISIONS.md`: decisions behind the skills, how they were tested and
  what they rest on, including the research of 2026-12-02.
- `benchmarks/results/full-run-a79f1eb.json`: per-key results of the full run.
- Evaluation tools (E1–E4): `tools/compare.py` (several runs per case,
  paired differences with a 95% interval clustered by case, stability),
  precision as hit / valid / noise in `grade.py`, a judge panel
  (`tools/panel.py`, majority vote, agreement and kappa, strict rubric in
  `tools/judge-brief.md`), a blind export without severity and confident
  wording, and recall-only duplication keys from the clone scanner
  (`tools/clone-key.py`).
- `skills/requesting-architecture-review/scripts/arch_scan.py`: a read-only
  scanner (standard library only, no build) that lists candidates for the
  architecture reviewer: fragment and whole-file clones, growth and moved
  code, hotspots and change coupling, project-reference cycles and rule
  violations, namespace/folder mismatches, over-engineering signals. Not yet
  used by the skill; its precision is not measured.
- `benchmarks/prior-art.md`: third-party .NET skills, Anthropic's reviewers,
  C# defect datasets and a clone detector, with what to borrow and what not.
- Adjudication of findings not in the answer key (blind, `adjudications/`),
  read by `grade.py`.
- Full run of all 35 cases, v0.1.0 against a79f1eb
  (`benchmarks/full-run-a79f1eb.md`).
- Canary set (`benchmarks/canary.txt`) and its first run
  (`benchmarks/canary-2ce153c.md`).
- `TESTING.md`: how changes to the skills are tested, old version against new.
- `tools/grade.py`: grades a reviewer report against an answer key (recall,
  false findings, trap hits, severity accuracy, verdict).
- `tools/check-links.py`: checks that relative Markdown links resolve.
- `tools/check-cases.py`: checks the layout of eval cases and answer keys.
- `tools/build-case.py`: builds eval case repositories and checks answer-key
  locations against them.
- Stage 1 eval set: 34 cases (logic, performance, security, architecture,
  test, core/full) on .NET Framework 4.8, .NET 10, Blazor and plain JavaScript.
- `tools/case-author-brief.md` and `tools/templates/`: brief for an
  independent case author, grader, scaffold and benchmark templates.
- CI workflow with the cheap checks only; no model runs.

## [0.1.0]

Baseline for old/new comparisons. The seven skills as they were in use before
this repository existed:

- `requesting-logic-review`, `requesting-performance-review`,
  `requesting-security-review`, `requesting-architecture-review`,
  `requesting-test-review`: one focused reviewer each.
- `requesting-core-review` (logic + performance) and `requesting-full-review`
  (all five), which run reviewers in parallel and merge their reports.
- All reviewer templates leave generated, vendored and build files and snapshot
  JSON out of the full diff.
