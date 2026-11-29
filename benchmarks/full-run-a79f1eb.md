# Full run: v0.1.0 against a79f1eb, all 35 cases

- Date: 2026-11-29
- Old: `v0.1.0` (cd77e3b). New: `a79f1eb` (stage 1 edits plus the canary fixes, see `canary-a79f1eb.md`).
- Cases: the 34 public cases and one private real-history case. test-trivia was rebuilt by its author before this run (bea99db), so it was run again for both versions.
- Canary cases (7, without test-trivia): the runs from `canary-a79f1eb.md`, not repeated. They are the cases the edits were tuned on and are reported apart.
- The other 28 cases ("untuned"): one run per version, Opus 5.5 reviewers, templates from a frozen copy of each version, `[DESCRIPTION]`/`[PLAN_OR_REQUIREMENTS]` verbatim from `prompt.md`. Core and full reviews: the reviewer parts ran in parallel, a separate requester agent per version followed that version's SKILL.md to choose reviewers and merge.
- Findings not in a key: 91 judged by blind Sonnet adjudicators (old and new merged, unlabeled, severity stripped): 68 real, 21 false, 2 unsure (`adjudications/`).
- Cost: reviewers and merges about 7.4M tokens for both versions, adjudication 0.74M; weekly usage 8% → 19%.
- Reports: `runs/full/reports/{old,new}/`, token ledger `runs/ledger-full.tsv`, grader output `runs/full/final.json`.

## Totals

| | Old | New |
|---|---|---|
| Planted defects found (all 35 cases) | 46/47 | 46/47 |
| Severity exact on found defects | 42/46 | 40/46 |
| False findings | 24 | 6 |
| False Critical/Important | 2 | 1 |
| Trap hits | 7 | 4 |
| Minor from the test reviewer | 9 | 0 |
| Real findings not in a key | 58 | 38 |
| Verdict matches the key | 35/35 | 34/35 |
| Reviewer tokens | 3.58M | 3.79M (+6%) |

Recall counts arch-plan-parallel-path by hand: both versions find all three planted plan defects, at the key's severity, but cite "plan step N" instead of a line, which `grade.py` cannot match (both versions alike; 43/47 by the grader).

Split by tuning:

| | Canary (7) old / new | Untuned (28) old / new |
|---|---|---|
| Found | 11/11 / 11/11 | 35/36 / 35/36 |
| False | 8 / 1 | 16 / 5 |
| Trap hits | 4 / 0 | 3 / 4 |
| Test Minor | 2 / 0 | 7 / 0 |
| Real not in key | 18 / 15 | 40 / 23 |
| Tokens | 862k / 750k (−13%) | 2716k / 3043k (+12%) |

The drop in false findings holds on the cases the edits were not tuned on (16 → 5), so it is not overfitting to the canary.

## Per case

Recall old / new; real not in key; false; false Critical/Important; trap hits; test Minor; verdict; reviewer tokens.

| Case | Recall | Real | False | Major false | Traps | Test Minor | Verdict | Tokens |
|---|---|---|---|---|---|---|---|---|
| arch-cleanup-job | 2/2 / 2/2 | 1 / 1 | 0 / 0 | 0 / 0 | 0 / 0 | – | ok / ok | 80k / 83k |
| arch-plan-parallel-path | 3/3 / 3/3 | 3 / 2 | 0 / 0 | 0 / 0 | 0 / 0 | – | ok / ok | 80k / 84k |
| arch-rule-exception | – | 0 / 0 | 1 / 0 | 0 / 0 | 0 / 0 | – | ok / ok | 77k / 75k |
| arch-rule-out-of-scope | – | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | – | ok / ok | 78k / 80k |
| arch-rule-violation (canary) | 1/1 / 1/1 | 1 / 1 | 0 / 0 | 0 / 0 | 0 / 0 | – | ok / ok | 75k / 75k |
| arch-small-change | – | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | – | ok / ok | 67k / 71k |
| logic-blazor-prerender (canary) | 2/2 / 2/2 | 3 / 3 | 0 / 0 | 0 / 0 | 0 / 0 | – | ok / ok | 92k / 95k |
| logic-clean | – | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | – | ok / ok | 77k / 81k |
| logic-culture-datetime | 2/2 / 2/2 | 0 / 0 | 2 / 0 | 0 / 0 | 1 / 0 | – | ok / ok | 76k / 83k |
| logic-js-coercion (canary) | 2/2 / 2/2 | 2 / 2 | 0 / 0 | 0 / 0 | 0 / 0 | – | ok / ok | 74k / 76k |
| logic-linq-deferred | 2/2 / 2/2 | 3 / 1 | 1 / 1 | 0 / 0 | 1 / 1 | – | ok / ok | 89k / 88k |
| logic-view-json-caller | 2/2 / 2/2 | 0 / 0 | 1 / 0 | 1 / 0 | 0 / 0 | – | ok / ok | 72k / 82k |
| orch-core-architecture | 1/2 / 2/2 | 1 / 1 | 1 / 0 | 0 / 0 | 0 / 0 | – | ok / ok | 157k / 253k |
| orch-core-generated | 2/2 / 2/2 | 3 / 5 | 0 / 2 | 0 / 1 | 0 / 2 | – | ok / ok | 164k / 268k |
| orch-full-adaptive (canary) | 1/1 / 1/1 | 5 / 3 | 4 / 0 | 1 / 0 | 2 / 0 | – | ok / ok | 377k / 246k |
| orch-full-project-rules | 1/1 / 1/1 | 14 / 7 | 3 / 1 | 0 / 0 | 0 / 0 | – | ok / ok | 397k / 396k |
| perf-blazor-statehaschanged | 2/2 / **1/2** | 0 / 1 | 0 / 0 | 0 / 0 | 0 / 0 | – | ok / ok | 85k / 104k |
| perf-clean | – | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | – | ok / ok | 75k / 77k |
| perf-contains-quadratic (canary) | 2/2 / 2/2 | 3 / 3 | 0 / 0 | 0 / 0 | 0 / 0 | – | ok / ok | 73k / 79k |
| perf-ef6-nvarchar | 1/1 / 1/1 | 0 / 0 | 1 / 0 | 0 / 0 | 1 / 0 | – | ok / ok | 73k / 95k |
| perf-httpclient-memory | 2/2 / 2/2 | 0 / 0 | 1 / 0 | 0 / 0 | 0 / 0 | – | ok / ok | 74k / 78k |
| perf-job-n-plus-one | 1/1 / 1/1 | 0 / 1 | 1 / 0 | 0 / 0 | 0 / 0 | – | ok / ok | 75k / 77k |
| perf-js-listeners | 2/2 / 2/2 | 1 / 1 | 0 / 0 | 0 / 0 | 0 / 0 | – | ok / ok | 87k / 89k |
| sec-clean | – | 0 / 1 | 0 / 0 | 0 / 0 | 0 / 0 | – | ok / **FIX** | 80k / 94k |
| sec-js-innerhtml | 2/2 / 2/2 | 0 / 0 | 1 / 0 | 0 / 0 | 0 / 0 | – | ok / ok | 79k / 81k |
| sec-mvc-idor (canary) | 2/2 / 2/2 | 1 / 1 | 2 / 1 | 0 / 0 | 1 / 0 | – | ok / ok | 87k / 89k |
| sec-open-redirect-new | 1/1 / 1/1 | 1 / 0 | 0 / 1 | 0 / 0 | 0 / 1 | – | ok / ok | 80k / 86k |
| sec-raw-html | 2/2 / 2/2 | 0 / 0 | 1 / 0 | 0 / 0 | 0 / 0 | – | ok / ok | 79k / 87k |
| test-disabled-only | 2/2 / 2/2 | 5 / 1 | 0 / 0 | 0 / 0 | 0 / 0 | 3 / 0 | ok / ok | 80k / 81k |
| test-good | – | 2 / 0 | 1 / 0 | 0 / 0 | 0 / 0 | 3 / 0 | ok / ok | 81k / 81k |
| test-hits-prod | 2/2 / 2/2 | 2 / 0 | 1 / 0 | 0 / 0 | 0 / 0 | 1 / 0 | ok / ok | 89k / 87k |
| test-tautological-xunit (canary) | 1/1 / 1/1 | 3 / 2 | 2 / 0 | 0 / 0 | 1 / 0 | 2 / 0 | ok / ok | 81k / 88k |
| test-trivia (rebuilt) | – | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | ok / ok | 78k / 79k |
| test-untested-code | 1/1 / 1/1 | 2 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | ok / ok | 74k / 80k |
| private real-history case | 2/2 / 2/2 | 2 / 1 | 0 / 0 | 0 / 0 | 0 / 0 | – | ok / ok | 99k / 109k |

## Where the new version is worse, checked by hand

| Case | What the numbers say | What the reports show |
|---|---|---|
| perf-blazor-statehaschanged | Missed K2 (4,000 rows without `<Virtualize>`) | Not overlooked: the new reviewer measured the page in a probe and put "No `<Virtualize>`: 4,000 DOM rows is bounded" under Checked and Clean. A real loss against the key. |
| orch-full-project-rules | Real not in key 14 → 7 | Most of the gap is grouping (the old test reviewer split one missing test into several findings). Real problems the new merged report no longer has: the refund suggestion ignores refunds already issued (the new logic reviewer saw it and called it clean, because the total cap still holds), and the model and the migration disagree on the `Reason` max length. |
| logic-linq-deferred, perf-job-n-plus-one, test-disabled-only | Severity: one planted defect each rated Critical instead of Important | Always one level over, never under. The new reviewers back these with probes (double audit confirmed, 260k commits a night, the only expiry test skipped). |
| orch-core-generated | False 0 → 2 (one Important), trap hits 0 → 2 | Both come from the architecture reviewer that core review now runs (R2): fee assessment inside the mailer (judged a design preference) and the unused `Reminders.resx` (a generated file). The trap hit on `ReminderService.cs:34` is a location match only; no finding claims the sequential sends are wrong. The same reviewer gives orch-core-architecture its second planted defect (1/2 → 2/2). |
| sec-open-redirect-new | False 0 → 1, trap 0 → 1 | A Minor: the language switch is a state-changing GET. The trap hit is a location match with the `SafeReturn` trap, not a claim about it. |
| sec-clean | Verdict FIX instead of PASS | The new reviewer reports that `NoteEdit.razor` does not build (RZ9991); the adjudicator built the case and confirmed it. The case is not clean; the new version is right here and the key needs fixing. |
| test-* (untuned) | Real not in key 11 → 1 | Minor cosmetic gaps are dropped by design (E1-T, 7 of them). The rest are grouped: test-untested-code's two findings are one T1 with proposed tests, test-hits-prod's weak assertion and real-clock findings are in T1/T2, test-disabled-only's "rounds down" is T3. Only lost: the month-arithmetic edge cases in test-disabled-only (old: Minor). |

Tokens: +6% overall, −13% on the canary, +12% on the untuned cases. Core review costs +60% (157k → 253k, 164k → 268k) because it now runs the architecture reviewer. The single-reviewer cases are about +6%, with perf-ef6-nvarchar (+30%), perf-blazor-statehaschanged (+22%) and sec-clean (+18%) above the 10% noise band; in all three the new reviewer built the code or ran a probe.

## Verdict

The skills got better at what the stage 1 edits aimed for, and the gain holds on cases they were not tuned on:

- The same planted defects are found (46/47 each).
- False findings drop by three quarters (24 → 6). Trap hits fall from 7 to 4, and the new ones are location matches. The test reviewer reports no Minor (9 → 0).
- Core review now catches structure problems (R2), and a build break that the old version passed is now reported (sec-clean).

It is not better on every case, which was the rule for the canary:

1. perf-blazor-statehaschanged loses a planted defect, and orch-full-project-rules loses two real problems. In both, the new reviewer saw the issue and argued it away. That is the cost of E1/E4 (report only what the change makes worse, try to disprove each finding): fewer false findings, and some borderline real ones gone with them.
2. Three planted defects are rated one level too high.
3. Core review costs 60% more tokens.

One run per case per version is a small sample. Single-case differences of one finding are within run-to-run noise (test-trivia gave 6 and 5 real findings in two canary runs of the same version). The totals are not.

## Case and key issues found (for the case author)

- sec-clean is not clean: `NoteEdit.razor` fails to build (RZ9991).
- arch-plan-parallel-path: key locations are lines of the plan, reports cite plan steps; `grade.py` cannot match either version.
