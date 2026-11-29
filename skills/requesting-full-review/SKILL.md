---
name: requesting-full-review
description: Use before merging or releasing a feature that touches endpoints, authentication, authorization, sessions, tokens, user input or data access, or whenever a thorough review of logic, performance, security, architecture and tests together is wanted
---

# Requesting Full Review (Logic + Performance + Security + Architecture + Tests)

Pick the focused reviewers this change needs, dispatch them in parallel, then merge their reports into one verdict.

**Core principle:** One focused reviewer per dimension beats one generalist on large diffs. Each one audits every caller for its own question and grades severity with its own rubric. A reviewer with nothing to look at only costs tokens, so it is skipped, and the report says so.

For changes with no security surface, **requesting-core-review** is cheaper (three reviewers: logic, performance and architecture; no security or test review).

## How to Request

1. Get the range:
   ```bash
   BASE_SHA=$(git merge-base <base-branch> HEAD)   # or HEAD~1 for a single task
   HEAD_SHA=$(git rev-parse HEAD)                  # or WORKTREE for uncommitted changes
   ```
2. Choose the reviewers. Read `git diff --stat` and skim the diff, without reviewing it:

   | Reviewer | Run it when the change |
   |---|---|
   | [logic](../requesting-logic-review/logic-reviewer.md) | always |
   | [security](../requesting-security-review/security-reviewer.md) | adds or changes an entry point (route, handler, job reading external data, webhook, upload, public link), authentication, authorization, sessions, tokens, input parsing, queries built from input, file or URL access, logging of user data, security configuration or dependencies |
   | [performance](../requesting-performance-review/performance-reviewer.md) | adds or changes queries, loops over collections, jobs, I/O, caching, async or blocking calls, rendering, or response payloads |
   | [architecture](../requesting-architecture-review/architecture-reviewer.md) | adds or moves types, modules, projects, references, contracts, stored data or processes, **or** written rules apply to the changed files (CLAUDE.md, AGENTS.md, `.cursor/rules`, copilot instructions, or rules you pass in `[PROJECT_RULES]`) |
   | [test](../requesting-test-review/test-reviewer.md) | changes tests, or changes behavior (any code that is not tests, docs or generated files), whether or not the repository has tests |

   When unsure, run it. Write down each skipped reviewer with a one-line reason.
3. In **one message**, dispatch one `general-purpose` subagent per chosen reviewer. Each subagent reads its own template, so you don't paste it in. Use absolute paths. Give all of them the same values:
   ```
   Read <abs path to template>. The text inside its fenced `prompt: |` block is
   your complete instructions: you are that reviewer. Placeholder values:
   [DESCRIPTION]: <what was built, plus volumes, roles/exposure and the test command if known>
   [PLAN_OR_REQUIREMENTS]: <requirements, or plan file path>
   [PROJECT_RULES]: <rules you learned from the user that no project file states, or "none">
   [REPO_PATH]: <repo>   [BASE_SHA]: <sha>   [HEAD_SHA]: <sha or WORKTREE>
   ```
4. Merge from the returned reports only. Do not re-read the diff:
   - Two findings with the same root cause become one row. Keep the highest severity and cite all IDs. Typical overlaps:
     - an IDOR (security) and a missing ownership test (tests)
     - an unbounded page size (performance and security)
     - an off-by-one (logic) and the test that misses it (tests)
     - a duplicated load method (architecture) and its extra query (performance)
   - Collect the reviewers' Pre-existing lines into one deduplicated list. They do not count toward the verdict.
   - Drop an "Outside my focus" line if another reviewer already reports it. Otherwise keep it under **Unverified**.
   - An Outside-my-focus line in the area of a skipped reviewer means the skip was wrong: run that reviewer now, on the same range, and merge its report before you report.
   - A change that does not build is Critical in the merged report, even when a reviewer mentions it only under Outside My Focus.
   - Overall verdict = the worst verdict of the reviewers that ran.
5. Report in this shape:

   ```
   ## Full Review: <BASE>..<HEAD> | Verdict: PASS / FIX BEFORE MERGE / BLOCK
   Reviewers: ran <list>; skipped <reviewer: reason>, ...
   ### Critical
   | ID(s) | Area | file:line | Problem | Fix |
   ### Important
   (same table)
   ### Minor
   (same table)
   ### Decisions Needed (from the architecture reviewer)
   ### Unverified (noticed outside a reviewer's focus)
   ### Pre-existing (not in the verdict)
   ### Test run
   <command and counts, from the test reviewer, or "test reviewer skipped">
   ```
6. Act on it:
   - **Critical:** fix now. Security Criticals come first.
   - **Important:** fix before merge.
   - **Minor:** fix it or record it.
   - **Pre-existing:** not caused by this change; record them, do not widen the change.
   - **Fix marked outside this change:** report it and ask. Do not widen the change on your own.
   - **Decisions Needed:** put them to the user. These are theirs to make.
   - Re-run only the reviewer(s) whose area the fix touched, on the fix range.
   - Push back with evidence where a reviewer is wrong (see superpowers:receiving-code-review).

## Common Mistakes

| Mistake | Fix |
|---|---|
| Dispatching the reviewers one after another | Send all chosen reviewers in one message. They are independent. |
| Running all five on every change | Choose by the table. Name each skipped reviewer and why. |
| Skipping a reviewer to save tokens when its trigger is present | When unsure, run it. A missed IDOR costs more than a review. |
| Merging by pasting the reports | Deduplicate and produce one table. The user wants one verdict. |
| Re-running every reviewer after a one-line fix | Re-run only the affected reviewer(s), on the fix range. |
| Leaving out rules you learned from the user | Reviewers see project files, not your conversations. Pass them in `[PROJECT_RULES]`. |
