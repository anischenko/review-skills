# Changelog

All notable changes to the skills are recorded here. Versions follow
[semantic versioning](https://semver.org/). A release tag is set only after the
full eval set ran without regression; its results go to
`benchmarks/<version>.md`.

## [Unreleased]

### Added
- `TESTING.md`: how changes to the skills are tested, old version against new.
- `tools/grade.py`: grades a reviewer report against an answer key (recall,
  false findings, trap hits, severity accuracy, verdict).
- `tools/check-links.py`: checks that relative Markdown links resolve.
- `tools/check-cases.py`: checks the layout of eval cases and answer keys.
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
