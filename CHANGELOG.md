# Changelog

All notable changes to the skills are recorded here. Versions follow
[semantic versioning](https://semver.org/). A release tag is set only after the
full eval set ran without regression; its results go to
`benchmarks/<version>.md`.

## [Unreleased]

### Changed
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

### Added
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
