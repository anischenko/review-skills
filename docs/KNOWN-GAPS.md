# Known gaps

Every weakness of the skills and of their measurement that we know of. Each entry includes:
- the evidence;
- where it was measured;
- what is planned for it.

Results on real commits come from two private .NET projects. They are given without names, paths or code, as in [COVERAGE.md](../COVERAGE.md). An entry is marked **fixed** only when a measurement shows the fix. A fix is not enough.

Update this file after every measurement: add new gaps, and mark fixed ones with the run that shows it.

Versions:
- **v0.1.0**: the skills before this repository.
- **a79f1eb**: stage 1 edits.
- **10fba89**: stage 1 plus fix round F1 and the .NET notes. This is the current version.

## Reviewers

### G1. Duplication left behind by a change (architecture), open

Evidence: real commits, v0.1.0 reviewer, 3 runs each. Keyed duplication findings were found in 5 of 18 runs: 25% recall on the 4 tuning commits and 25% on the 2 holdout commits. The synthetic case for the same check found 2 of 2.

What the reviewer misses:

| Pattern | Found |
|---|---|
| A fix applied to one copy of a flow; the copy in a sibling host or app keeps the bug | 0/3 |
| A shared method extracted; the old hand-written copies stay in the callers | 1/3, and rated one level too low |
| An endpoint marked unused but still reachable keeps its own copy of the flow and skips the new behaviour | 0/3 |
| One more copy of a block already repeated many times in a view script | 0/3 |
| A second cache of the same data with a different lifetime | 1/3 |

In the first pattern all three runs saw the unfixed copies. They filed them as Pre-existing and called the edit "a behaviour fix, not structure".

Cause: the reviewer reads the diff and seldom looks for copies of the changed code elsewhere. In addition:
- the scope rule pushes an unfixed copy into "old problems";
- an edit inside a method body is treated as out of the architecture reviewer's focus.

Plan:
- item 23: ways to catch duplicates, compared by measurement;
- item 11: measure-first with the scanner, and a rule that an edit repeating existing logic counts as structural;
- item 12: re-measure.

The current architecture reviewer (a79f1eb and later) has not been run on real commits yet. Plan item 11 added a copy search and the scanner to it; that is not measured yet (item 12).

The built-in `/code-review high` misses the same patterns on the same commits, 0/3 each, and has about four times the noise ([comparison](../benchmarks/compare-builtin-code-review.md)). The built-in `/simplify` edits the change instead of reporting. On the same commits it fully fixed none of the 9 keyed key-runs and partly fixed 2 ([comparison](../benchmarks/compare-builtin-simplify.md)). So no ready-made tool closes this gap.

### G2. Severity one level off, partly fixed

Evidence:

| Source | Runs | What happened |
|---|---|---|
| Synthetic, full run (a79f1eb) | 1 run per case | 3 keyed findings one level too high; v0.1.0 was exact on all of them |
| Synthetic, F1 re-run | 6 runs | still one level too high in 5 |
| Real commits, v0.1.0 architecture | 3 runs | one finding too high in all 3 runs, another too low |
| Synthetic, release run (v0.2.0) | 1 run per case | 41 of 45 exact: 1 too high, 3 too low; the job N+1 is Important again |

Severity is the weakest metric: 40 of 46 exact in the full run.

Item 15a added a severity rule to every template. In the release run ([v0.2.0](../benchmarks/v0.2.0.md)), too-high findings fell from 4 (a79f1eb) to 1. Too-low rose from 2 to 3, each one level and each with a "Would be <higher> if" line. The rule has not been measured on real commits yet (item 12).

### G3. Real borderline defects argued away, fixed in one run each

Evidence:
- **Fixed in F1, 2 of 2 runs.** In the full run, a79f1eb argued away an unvirtualized 4,000-row list as "bounded".
- **Not re-run.** In `orch-full-project-rules`, a79f1eb lost two real problems that the old version reported:
  - a refund suggestion that ignores refunds already issued;
  - a model/migration length mismatch.

- **Fixed in the release run, 1 run.** v0.2.0 reported both of them again, and the judges found both real.

Plan: item 20 (several runs) would show whether this holds.

### G4. False findings on real code, open

Evidence: real commits, v0.1.0 architecture reviewer.

- **Clean commits.** The verdict was wrong in 3 of 6 runs (FIX BEFORE MERGE instead of PASS).
- **Trap hits.** A finding on a looks-wrong-but-correct trap came up 8 times in 19 runs.
- **Holdout noise.** The holdout commits got 2.83 false findings per commit, all Minor. The tuning commits got 0.67. Typical false findings:
  - costs that appear only if something is added later ("if a second split test arrives");
  - objections to an additive change that a written project rule requires;
  - objections to code moved without change.

No false Critical or Important finding came up on real commits. On synthetic cases, false findings fell from 24 to 6 (v0.1.0 → a79f1eb) and to 4 in v0.2.0, with no trap hit and no false Critical or Important.

Plan:
- items 11 and 14: no findings on hypothetical future costs; follow written rules that require a choice;
- item 19: a separate agent that tries to disprove each finding.

### G5. Unstable results across runs, open

Evidence:
- On the holdout commits, no keyed finding was found in more than 1 of 3 runs.
- Over all 6 real commits, 2 of 6 keyed findings found at least once were found in every run.

Plan: item 20, several passes with merging or voting, measured against cost.

### G6. Core review cost, open

Core review costs 60% more tokens since it runs the architecture reviewer (a79f1eb); in the release run the two core cases cost about 50% more than with v0.1.0. Plan: item 14, run the architecture reviewer only when the change adds files, projects or dependencies, or the project has written rules.

### G7. Edits not measured yet, open

- The .NET notes in 10fba89 are not measured. They cover read-check-write races, DI lifetime, the tenant filter, unbounded `WhenAll`, EF InMemory and others.
- The full run and the canary have not been repeated on 10fba89. F1 re-ran 8 cases only.

Plan: item 26 (cases written for these checks) and item 16 (real C# bugs), each run before and after the change.

## Measurement

### M1. Most checks are not measured

[COVERAGE.md](../COVERAGE.md) lists 66 checks:

| Reliability | Checks |
|---|---|
| Measured by at least 2 cases | 13 |
| One case | 19 |
| No case | 28 |
| Planned, not in any skill yet | 6 |

Only 7 checks are measured on real commits. TypeScript and React have no notes and no cases.

Weakest areas:
- **Security:** 8 of 11 checks have no case:
  - authentication;
  - tokens;
  - configuration;
  - data exposure;
  - injection;
  - over-posting;
  - changed security helpers at their callers;
  - tenant filter.
- **Architecture:** no case at all for over-engineering:
  - `arch.abstraction-fit`;
  - `arch.need`;
  - `arch.spread`;
  - `arch.next-changes`.

  Yet this is a main concern for real code.
- **No case for these rules:** read-only checkout, prompt injection in the diff.

Plan:
- item 26: at least 2 cases per check, a real one where possible;
- item 25: real-commit keys for over-engineering.

### M2. Synthetic cases overstate real recall

`arch.existing-mechanism` (duplication):

| Source | Found |
|---|---|
| Synthetic | 4 of 4 |
| Real commits | 5 of 18 runs |

Synthetic cases are small and built around one defect. COVERAGE.md therefore shows synthetic and real results in separate columns and lists such gaps.

### M3. Judges disagree on architecture findings

Two judges (Opus, Sonnet) agreed on:

| Commits | Agreement | Kappa |
|---|---|---|
| Holdout | 14 of 27 | about 0.2 |
| One tuning commit | 5 of 8 | 0.39 |

A third judge decided the disputes, 12 of 13 as false. Verdicts rest on the code owner's written rules.

Open owner question: does the rule "cache keys start with the site code" cover a shared service key that contains the site code but does not start with it?

### M4. Small samples

- 6 real commits.
- Recall rests on 6 keyed findings.
- The full run had one run per synthetic case and version, so only large shifts are visible.

Plan: 3 runs per commit (done for the baseline); more real commits in items 25 and 16.

### M5. Case and key defects

- **Fixed in item 17, confirmed by the release run:**
  - `sec-clean` did not build (RZ9991, then CS0542). Its independent author fixed both errors, and both commits now build. v0.2.0 gives PASS there.
  - `arch-plan-parallel-path`: the key cites plan lines, but reports cited plan steps, so the grader could not match them. The template now asks for the plan's file:line along with the step. The v0.2.0 report is graded 3/3 without counting by hand.
  - `logic-linq-deferred`: the adjudications conflicted on "repeated status values return duplicate orders". A third judge decided false: the requirement does not cover repeated input.
- Two real commits keyed as clean got real findings confirmed by the judges. The keys stay as the independent author wrote them.
  - On one of them, both our reviewer and the built-in `/code-review` found the same regression: day-first dates parsed month-first. The owner fixed it in the next commit, so that clean key is wrong for a bug-finding reviewer.

- **Open, owner's decision: `test-good`.** The key expects PASS. v0.2.0 ran two real mutations of the coupon service, and both survived the suite: rounding every discount up, and a limit per customer instead of per coupon. It answered FIX BEFORE MERGE. Both judges found both findings real, and so did an earlier adjudication for the second one. The test reviewer's rubric makes "any changed behavior with no test that would fail" Important, so the rubric and the key disagree. Options:
  - accept FIX BEFORE MERGE in the key;
  - make a surviving mutant on a non-money path Minor, which would bring back the Minor level the test reviewer dropped in E1-T.

Plan: items 17 and 15; `test-good` waits for the owner.

### M6. Scanner recall not measured

No clone-based recall-only key survived the filters on the real commits. The scanner's precision is also unmeasured. Plan: items 23 and 11.

### M7. Reproducibility

- **Lost case.** The private real-history case from the full run cannot be re-run: its workspace is gone, and its commit is in no local repository. The release run covers the 34 public cases only.
- **Lost reports.** Reports of the first F1 attempt were lost with a cleared temporary folder, and the run was repeated. Reports now go to `runs/` or `private-evals/`.
- **Commit hashes.** Hashes cited in older benchmark files no longer exist on GitHub after commits were merged.
