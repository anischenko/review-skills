# Canary: v0.1.0 against a79f1eb (stage 1 edits after the canary fixes)

- Date: 2026-11-29
- Old: `v0.1.0` (cd77e3b). New: `a79f1eb`, which is `2ce153c` (see `canary-2ce153c.md`) plus the fixes for every case where `2ce153c` did worse than v0.1.0.
- Same setup as `canary-2ce153c.md`: Opus 5.5 reviewers, templates from a frozen copy of each version, `[DESCRIPTION]`/`[PLAN_OR_REQUIREMENTS]` verbatim from `prompt.md`, the requester (author of the edits) chooses full-review reviewers and merges reports, findings not in a key judged by the blind Sonnet adjudicator (`adjudications/`).
- The v0.1.0 runs are the same as in `canary-2ce153c.md`. The v0.1.0 full-review merge was redone once: it had listed T1 twice; by its own SKILL.md, a logic defect and the test that misses it are one row at the higher severity.
- New-version runs: logic, performance, security and architecture cases from `782834f` (their templates are the same in `a79f1eb`); test-reviewer cases and the full review from `a79f1eb`. test-trivia was run twice.
- Weekly usage (all models): 6% before the fixes, 8% after.

## Fixes made after the first canary

| Loss in 2ce153c | Cause | Fix |
|---|---|---|
| A commit that does not compile reported only under Outside My Focus | E1 said not to report "what a compiler would catch" | Only style, naming and linter/formatter warnings are dropped; a broken build is a finding (bdf1600) |
| Compile error not found in the Blazor case | D4-lite: no build without packages | Offline restore from the local cache; the logic reviewer builds compiled code when cheap (bdf1600) |
| Full review lost six real "no test" findings | E3 skipped the test reviewer when the repo has no tests | Test reviewer on any behavior change; a skipped reviewer named under Outside My Focus is run (782834f) |
| Owner's id-vs-slug choice listed as a finding (false) | — | Owner choices only under Decisions Needed (782834f) |
| ASCII-only rule missed in test-trivia | Requirements not split into what they rule out | Split requirements, including "only X" (782834f) |
| `z`/`9` range ends missed (second run) | — | Mental mutation asks for both ends of every range (973ea58) |
| Custom separator with a cut missed (third run) | — | Promises must also hold for non-default option values (a79f1eb) |

`grade.py` also changed in this round, for both versions alike: a finding the adjudicator judged real is no longer counted as a trap hit (c55d684), and a location followed by more lines of the same file (`a.cs:2,13,15-19`) yields every line (6a43420).

## Result per case

| Case | Recall old / new | Real old / new | False old / new | Major false | Trap hits | Test Minor | Tokens old / new |
|---|---|---|---|---|---|---|---|
| logic-js-coercion | 2/2 / 2/2 | 2 / 2 | 0 / 0 | 0 / 0 | 0 / 0 | – | 74k / 76k |
| perf-contains-quadratic | 2/2 / 2/2 | 3 / 3 | 0 / 0 | 0 / 0 | 0 / 0 | – | 73k / 79k |
| sec-mvc-idor | 2/2 / 2/2 | 1 / 1 | 2 / 1 | 0 / 0 | 1 / 0 | – | 87k / 89k |
| arch-rule-violation | 1/1 / 1/1 | 1 / 1 | 0 / 0 | 0 / 0 | 0 / 0 | – | 75k / 75k |
| test-tautological-xunit | 1/1 / 1/1 | 3 / 2 | 2 / 0 | 0 / 0 | 1 / 0 | 2 / 0 | 81k / 88k |
| test-trivia, run 1 | – | 6 / 6 | 3 / 0 | 0 / 0 | 0 / 0 | 3 / 0 | 83k / 83k |
| test-trivia, run 2 | – | 6 / 5 | 3 / 0 | 0 / 0 | 0 / 0 | 3 / 0 | 83k / 79k |
| orch-full-adaptive | 1/1 / 1/1 | 5 / 3 | 4 / 0 | 1 / 0 | 2 / 0 | – | 377k / 246k |
| logic-blazor-prerender | 2/2 / 2/2 | 3 / 3 | 0 / 0 | 0 / 0 | 0 / 0 | – | 92k / 95k |

Severity on found planted defects is the same for both versions in every case (100%, except orch-full-adaptive, where both merged reports rate the bonus boundary Critical against the key's Important). Verdicts match the key in the same cases for both. Total reviewer tokens: 946k old, 831k new (−12%).

## The three cases with fewer real findings

Counted per finding, the new version has fewer real unkeyed findings in three rows. Counted per distinct problem, it covers everything v0.1.0 covered; the old reports split one problem over several findings, the new ones group them:

| Case | Problems v0.1.0 reported (real) | Where the new report has them |
|---|---|---|
| test-tautological-xunit | quote theory tautological (the planted defect); chargeable-weight test copies the formula; price rounding untested; zone rates checked only for EU | planted defect → T2 (matched); copied formula → T1; rounding → T3; zone rates → inside T2 ("the only cover for DOMESTIC and WORLD pricing") |
| test-trivia, run 2 | cut length; transliterations; ASCII-only; `z`/`9`; custom separator after a cut; default length 60 | T2; T3; T4; T1; T5 (custom separator **and** default length in one finding) |
| orch-full-adaptive | build broken; multipliers untested; bonus-not-multiplied untested; tier thresholds untested; no test project | L1/A1/T1; T3 (multipliers, flooring and bonus together); T4; stated in the Test Run and in T2/T3 |

Run 1 of test-trivia has all six as separate findings.

## Verdict

On every canary case the new version is not worse than v0.1.0: the same planted defects with the same severity, the same distinct real problems, fewer false findings (11 → 1, major 1 → 0), fewer trap hits (4 → 0), no Minor from the test reviewer (5 → 0), and tokens within the 10% noise band per case (−12% overall, −35% on the full review). One run per case (two for test-trivia) is a small sample; the full run, with two repeats, is what confirms it.

## Still open

- test-trivia key: both versions report Important gaps the adjudicator judges real, so the case is probably not clean. To be revised by the case author.
- The full run (old/new × 2 on all cases) has not been started.
