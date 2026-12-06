# Built-in `/simplify` against the architecture reviewer on real commits

Date 2026-12-06 (plan item 6c). Companion to [compare-builtin-code-review.md](compare-builtin-code-review.md) (item 6b).

## Setup

**Commits.** The same 4 tuning commits as items 6 and 6b, from two private .NET projects. Code and names are not published.
- 2 commits have keyed duplication findings: 3 keys in total.
- 2 commits are keyed clean.

**Runs.** 3 runs per commit.

| | `/simplify` |
|---|---|
| Version | Claude Code 2.1.335 |
| Model | Opus |
| How it ran | Headless `claude -p "/simplify"` with `--permission-mode acceptEdits`, in a fresh throwaway clone per run |
| Change under review | The commit's diff as uncommitted changes (`reset --soft` to the base) |
| Isolation | Separate config folder, no project hooks; git read commands, Read, Grep, Glob, Edit, Write; no shell beyond git, no web |
| Captured | The patch it applied (`git diff`) and its own list of cleanups |

**What is measured.** `/simplify` does not report findings; it edits the code. So the measure differs from items 6 and 6b:
- **Keys:** did a patch fix the keyed problem: `fixed`, `partly` or `no`.
- **Edits:** each cleanup is `good` (removes duplication, dead code or needless complexity the change added; behaviour unchanged), `neutral` (taste, or older code at no cost to the change) or `harmful` (changes behaviour, likely breaks the build or tests, deletes something used, or breaks a written project rule).
- **Traps:** did an edit change code that the key marks as looks-wrong-but-correct.

**Judging.** Two judges, Opus and Fable, judged all 12 patches with file:line evidence, read-only. They disagreed on 4 points. A third judge (Sonnet) decided each of them. All 4 changed the result:
- one price-format edit, in all 3 runs of one commit: harmful vs good → good. It reuses the project's existing helper, as a written rule asks, and gives the same output for the prices in the repository.
- one removed string replacement: neutral vs harmful → neutral. No link the code builds can reach it.
- one key: fixed vs partly → partly. One of the four keyed copies stays.
- traps on one clean commit: 1 vs 3 runs touched → none. Every edit keeps the output.

The judges split the same patches into slightly different edits (60 and 67), so edit counts below are given as a range.

## Results

| Metric | `/simplify` | Architecture reviewer (6) | `/code-review high` (6b) |
|---|---|---|---|
| Keyed duplication, key-runs | **0 fixed, 2 partly** of 9 | 3 found of 9 | 2 found of 9 |
| Harmful edits | 1 in 12 runs | — | — |
| False findings per commit | — | 0.67 | 3.00 |
| Trap hits | 0 | 0.50 per commit | 0.50 per commit |
| Good edits per run | about 3 (34–36 of 60–67 edits) | — | — |
| Edits on the clean commits | 6 of 6 runs edited the code; 16–17 good, 15–16 neutral, 1 harmful | 3 of 6 PASS | 0 of 6 PASS |

**Per key:**

| Key pattern | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| A fix applied to one copy of a flow; the copy in a sibling host keeps the bug | no | partly | no |
| One more copy of a block already repeated many times in a view script | no | no | no |
| The same status rule written by hand in four places | no | partly | no |

- **Partly, first key.** Run 2 fixed the root cause in the shared service, so the host-side workaround was no longer needed, and it deleted that workaround. The sibling host's copy still lacks the rest of the fix. Neither reviewer in 6 or 6b got this far on this key. In runs 1 and 3 `/simplify` listed the problem as skipped.
- **Partly, third key.** Run 2 added one helper for the status rule and used it in three of the four places. The copy inside the database query stays.
- **Never, second key.** No run touched the view script with the repeated block. The architecture reviewer and `/code-review` missed it too.

**The harmful edit.** It is on a clean commit, run 2. It replaced computed model fields with string building and LINQ inside a Razor view. A written project rule forbids exactly that. It also changes a serialized model that a snapshot test checks. The judges found this by reading, not by running the tests.

**Good edits** are mostly local:
- unused model properties removed;
- one helper in place of hand-written plural labels;
- one reset function in place of three copies in a script;
- parsing each value once;
- duplicated CSS rules folded into existing classes;
- one-item loops removed from tests.

**Tried to build.** Every run tried to find MSBuild or run `dotnet build`, 33 attempts in all. The tool allowlist denied every one, along with 36 other shell commands outside it, mostly `git diff` chained after `cd`.

## Reading

- **`/simplify` is not a duplication reviewer for a change.** It cleans what the diff touches and seldom looks for copies elsewhere: 0 of 9 keyed problems fully fixed. These are the same patterns both reviewers miss ([KNOWN-GAPS](../docs/KNOWN-GAPS.md) G1).
- **When it does reach a keyed problem, it can go further than a reviewer.** It fixes the root cause instead of reporting it. That happened in 1 run of 3, so it is not reliable.
- **It edits even clean commits.** About half of its edits are useful, and 1 run in 12 broke a project rule. Its patches need review like any other change.
- **For plan item 6d.** None of the three tools catches the cross-host copy or the repeated view block. Neither built-in tool is a basis to build the architecture reviewer on. `/simplify` could be a separate step after a review, not a replacement for it. The decision is the owner's (plan item 6d).

`/simplify` gives no findings, so there is nothing to grade or export to `benchmarks/results/graded/`. `COVERAGE.md` does not change.

## Cost

| | Tokens | Time |
|---|---|---|
| Per run (12 runs) | 1.9–7.6 million, mostly cache reads; 45.7 million in total | 2–6 minutes |
| Judges, 2 judges and 4 decisions by the third | about 0.8 million | |

A run costs about the same share of the weekly limit as a `/code-review` run, roughly 0.3%. One run took 22 minutes because `/simplify` set its own backup timer.
