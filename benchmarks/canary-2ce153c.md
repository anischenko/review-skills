# Canary: v0.1.0 against 2ce153c (stage 1 edits)

- Date: 2026-11-29
- Old: `v0.1.0` (cd77e3b). New: `2ce153c` (E1, E1-T, E4, E5, E6, D4-lite, R1, R2, E3, T-U, stack notes and packs).
- Reviewer model: the session default (Opus 5.5). One reviewer subagent per run, dispatched as each version's SKILL.md describes, templates read from a frozen copy of that version outside the repository. `[DESCRIPTION]` and `[PLAN_OR_REQUIREMENTS]` are taken verbatim from the case's `prompt.md`; `[PROJECT_RULES]` is "none".
- Cases: the 8 in `canary.txt`, one run per case and version. The four calibration cases reuse their v0.1.0 calibration runs.
- Full review: the requester (the author of the edits) chose the reviewers by the new SKILL.md table and merged the reports. That step is not blind.
- Grading: `tools/grade.py` with the answer keys. Findings not in a key were judged by a blind adjudicator (Sonnet 5.5; old and new findings merged, unlabeled, severity and IDs removed): `adjudications/<case>.json`.
- Weekly usage (all models): 4% before the edits, 6% after the canary and the adjudication.

## Summary

| Metric | v0.1.0 | 2ce153c |
|---|---|---|
| Planted defects found | 11/11 | 11/11 |
| Severity exact on found defects | 100% | 100% |
| Findings not in a key | 37 | 20 |
| … judged real (real-unkeyed) | 25 | 14 |
| … judged unsure | 1 | 1 |
| … judged false | 11 (1 major, 10 Minor) | 5 (0 major, 5 Minor) |
| Trap hits (any unkeyed finding within 3 lines of a trap) | 11 | 5 |
| Minor findings from the test reviewer (must be 0) | 5 | 0 |
| Verdict as expected | 7/8 | 7/8 |
| Reviewer tokens, all 8 cases | 946,292 | 709,529 (−25%) |
| … single-reviewer cases (7) | 568,470 | 562,095 (−1%) |
| … full review (1 case) | 377,822 (5 reviewers) | 147,434 (2 reviewers, −61%) |

Adjudication cost: 648,805 Sonnet tokens for 56 findings.

## Per case

| Case | Recall old / new | Unkeyed old / new | Real old / new | False old / new | Trap hits old / new | Tokens old / new |
|---|---|---|---|---|---|---|
| logic-js-coercion | 2/2 / 2/2 | 2 / 2 | 2 / 2 | 0 / 0 | 0 / 1 | 74,439 / 76,854 |
| perf-contains-quadratic | 2/2 / 2/2 | 3 / 3 | 3 / 3 | 0 / 0 | 0 / 0 | 73,574 / 78,254 |
| sec-mvc-idor | 2/2 / 2/2 | 3 / 3 | 1 / 1 | 2 / 2 | 1 / 0 | 87,647 / 90,592 |
| arch-rule-violation | 1/1 / 1/1 | 1 / 2 | 1 / 1 | 0 / 1 | 1 / 1 | 75,109 / 75,165 |
| test-tautological-xunit | 1/1 / 1/1 | 5 / 1 | 3 / 1 | 2 / 0 | 2 / 1 | 81,725 / 82,129 |
| test-trivia (clean) | – | 9 / 4 | 6 / 4 | 3 / 0 | 1 / 1 | 83,711 / 79,039 |
| orch-full-adaptive | 1/1 / 1/1 | 11 / 2 | 6 / 0 | 4 / 1 | 6 / 0 | 377,822 / 147,434 |
| logic-blazor-prerender | 2/2 / 2/2 | 3 / 3 | 3 / 2 | 0 / 1 | 0 / 1 | 92,265 / 80,062 |

## Verdict

By the rule in TESTING.md the new version is **better**: recall is unchanged, false findings drop from 11 to 5 (major from 1 to 0), the test reviewer reports no Minor findings, and tokens fall by 25%, almost all of it from the adaptive full review. One run per case on 8 cases is a small sample; differences of one or two findings per case are noise.

The drop in real-unkeyed findings (25 to 14) is worth reading case by case:

- **orch-full-adaptive (6 → 0):** the new full review skipped the test reviewer because the repository has no tests, by the E3 rule "changes behavior and the repository has tests". The old test reviewer's six "no test for this rule" findings were judged real. The new merged report did flag the gap under Unverified, and SKILL.md says such a line means the skip was wrong, but nothing re-ran the reviewer. The old logic reviewer also reported the generated file that breaks the build as Critical; the new one, which leaves generated files out of the diff, mentions it only under Outside My Focus.
- **test-tautological-xunit (3 → 1):** mostly counting. The old T1 is the planted defect described a second time without the key's keywords, and the old T4 (zone rates checked only for EU) is covered in the new run by T3, which matched the key as a split. Nothing material was lost. The old Minor items (T5, T6) were judged false.
- **test-trivia (6 → 4):** all real items on both sides are Important. The new report merges the old "cut length" and "default of 60" items into one, and does not raise the old T3 (the ASCII-only rule, `char.IsLetterOrDigit` mutant survives): one Important missed. The old Minor items were all judged false; the new version reported none.
- **logic-blazor-prerender (3 → 2):** the old reviewer built and ran the app and found that the new page does not compile (`Product?` resolves to the page component); the new reviewer did not build, marking its probes "not run: dependencies" under D4-lite.

## test-trivia: the key is probably wrong

The case is keyed as clean (only cosmetic weaknesses), but both versions, independently, reported Important gaps that the adjudicator judged real: half of the transliteration table untested (mutants that drop `é` or `ä` survive, confirmed by running them), trimming after a cut tested only with the default separator, the cut length and the default length of 60 not pinned, and the `z`/`9` range ends never used. All of these are Important, so this is not Minor noise that E1-T is meant to drop. v0.1.0 also reported three Minor items (naming styles, repeated setup, an equivalent mutant), all judged false; the new version reported none. So E1-T works here, and the key needs a fix by the case author in its own commit.

## Follow-ups

1. **E3, test reviewer trigger:** run it whenever the change alters behavior, also when the repository has no tests (untested money or business rules are exactly what it reports), or make the controller re-run a skipped reviewer when the merged report has an Outside-my-focus line in its area.
2. **D4-lite, dependencies:** say explicitly that an offline restore from the local package cache (NuGet, npm) is allowed, so build-based probes still run; only downloads are off.
3. **test-trivia key:** to be revised by the case author.
4. **Full run (old/new × 2 on all cases):** not started; see the cost estimate in the session report.
