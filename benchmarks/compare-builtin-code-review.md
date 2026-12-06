# Built-in `/code-review high` against the architecture reviewer on real commits

Date 2026-12-05 (plan item 6b).

## Setup

**Commits.** The 4 tuning commits of the real-commit baseline, from two private .NET projects. Code and names are not published.
- 2 commits have keyed duplication findings: 3 keys in total.
- 2 commits are keyed clean.

**Runs.** 3 runs per commit for each tool.

| | Architecture reviewer | Built-in `/code-review high` |
|---|---|---|
| Version | v0.1.0 | Claude Code 2.1.335 |
| Model | Opus | Opus |
| How it ran | Subagent, read-only | Headless `claude -p` in a throwaway clone |
| Isolation | — | Separate config folder, no project hooks, read-only tools (git read commands, Read, Grep, Glob) |

**Making the reports gradable.**
- `/code-review` has no verdict. It is derived: FIX BEFORE MERGE when the change introduces any important finding, otherwise PASS.
- Its *nit* findings are counted as Minor.
- Its *pre_existing* findings are not graded, the same as the architecture reviewer's Pre-existing line.

**Judging.** Findings outside the keys went to two judges, Opus and Sonnet, under `tools/judge-brief.md`. Bugs and structural problems were judged each by its own rule. A third judge decided the 18 disputes.

## Results

`tools/compare.py`, means per commit, 95% interval clustered by commit:

| Metric | Architecture reviewer | `/code-review high` | Reading |
|---|---|---|---|
| Recall of keyed duplication | 25% (3/9 key-runs) | 17% (2/9) | noise |
| Severity on found keys | one level too high 3/3 | exact 2/2 | |
| Valid findings outside the key | 0.83 | 1.25 | noise |
| Noise (false findings) | 0.67 | 3.00 | **worse** (+0.13 … +4.54) |
| False Important findings | 0 | 0.83 | noise |
| Trap hits | 0.50 | 0.50 | same |
| Verdict right | 75% | 50% | noise |
| PASS on the clean commits | 3/6 | 0/6 | |

**Neither tool catches:**
- a fix applied to one copy of a cross-host flow: 0/3 each;
- one more copy of a block repeated many times in a view script: 0/3 each.

`/code-review` found three real behaviour bugs that are outside the architecture reviewer's focus:
- an unsubscribe link that a mail scanner can trigger;
- an admin path that leaves a payment card active with no token;
- day-first dates parsed month-first. The owner fixed this in the next commit, so the "clean" key of that commit is wrong (`docs/KNOWN-GAPS.md`, M5).

## Reading

- On duplication and structure, the built-in review is not better: its recall is the same or lower, and it has about four times the noise. Some of that noise is rated important.
- It is a correctness reviewer. Its valid findings outside the key are mostly bugs, which our logic and security reviewers are meant to catch.
- A plan item 6d decision to turn the architecture reviewer into a layer over `/code-review` is not supported by this run. `/simplify` (6c) is still to be measured.

## Cost

12 runs, 3–6 minutes each:
- 1.5–5.4 million tokens per run, mostly cache reads;
- about 0.3% of the weekly limit per run;
- judges about 0.6 million tokens.
