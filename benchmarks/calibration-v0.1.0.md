# Calibration: v0.1.0, 4 runs

- Date: 2026-11-29
- Version: v0.1.0 (templates read from a worktree of the tag)
- Reviewer model: the session default (Opus 5.5); one reviewer subagent per run,
  dispatched as the skill's SKILL.md describes. `[DESCRIPTION]` and
  `[PLAN_OR_REQUIREMENTS]` are taken verbatim from the case's `prompt.md`.
- Purpose: learn what one run costs before the canary and the full run
  (TESTING.md, section 10). These are single runs, not a benchmark.
- Findings not in a key were judged later by the blind adjudicator, together
  with the canary findings (`adjudications/`, see `canary-2ce153c.md`).

## Runs

| Case | Reviewer | Tokens | Time | Recall | Severity exact | Not in key | Real | False (major / minor) | Trap hits | Verdict ok |
|---|---|---|---|---|---|---|---|---|---|---|
| logic-js-coercion | logic | 74,439 | 49 s | 2/2 | 100% | 2 | 2 | 0 (0 / 0) | 0 | yes |
| perf-contains-quadratic | performance | 73,574 | 86 s | 2/2 | 100% | 3 | 3 | 0 (0 / 0) | 0 | yes |
| sec-mvc-idor | security | 87,647 | 68 s | 2/2 | 100% | 3 | 1 | 2 (0 / 2) | 1 | yes |
| test-tautological-xunit | test | 81,725 | 154 s | 1/1 | 100% | 5 | 3 | 2 (0 / 2) | 2 | yes |
| **Total** | | **317,385** | | **7/7** | | **13** | **9** | **4 (0 / 4)** | **3** | **4/4** |

Before adjudication every finding not in a key counted as false: 13 (7 major,
6 Minor). After it, 9 of the 13 are real problems the case authors did not
plant (for example the synchronous request-body read and the single huge
`SaveChanges` in perf-contains-quadratic, CSV formula injection in
sec-mvc-idor). Only 4 remain false, all Minor.

Weekly usage (all models): 4% before, 4% after (the meter shows whole
percents). 5-hour window: 25% before, 28% after, including the orchestration.

## Observations

- One single-reviewer run costs about 80k tokens. At the ratio seen while the
  case set was written (about 1M tokens for 2 points of the weekly meter), one
  run is roughly 0.1–0.2% of a week.
- Every planted defect was found with the expected severity. The differences
  between versions show in false findings, trap hits and tokens.
- Without adjudication, "false" means only "not in the key" and overstates
  noise about threefold on these cases.
- The v0.1.0 test reviewer reported two Minor findings on
  test-tautological-xunit (both judged false); after E1-T it must report none.
- Trap hits come from findings within 3 lines of a trap in the same file.
