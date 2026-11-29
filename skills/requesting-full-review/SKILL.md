---
name: requesting-full-review
description: Use before merging or releasing a feature that touches endpoints, authentication, authorization, sessions, tokens, user input or data access, or whenever a thorough review of logic, performance, security, architecture and tests together is wanted
---

# Requesting Full Review (Logic + Performance + Security + Architecture + Tests)

Dispatch five focused reviewers in parallel, then merge their reports into one verdict.

**Core principle:** One focused reviewer per dimension beats one generalist on large diffs. Each one audits every caller for its own question and grades severity with its own rubric.

For changes with no security surface, **requesting-core-review** is cheaper (two reviewers: logic and performance, no security, architecture or test review).

## How to Request

1. Get the range:
   ```bash
   BASE_SHA=$(git merge-base <base-branch> HEAD)   # or HEAD~1 for a single task
   HEAD_SHA=$(git rev-parse HEAD)                  # or WORKTREE for uncommitted changes
   ```
2. In **one message**, dispatch five `general-purpose` subagents, one per template:
   - [logic-reviewer.md](../requesting-logic-review/logic-reviewer.md)
   - [performance-reviewer.md](../requesting-performance-review/performance-reviewer.md)
   - [security-reviewer.md](../requesting-security-review/security-reviewer.md)
   - [architecture-reviewer.md](../requesting-architecture-review/architecture-reviewer.md)
   - [test-reviewer.md](../requesting-test-review/test-reviewer.md)

   Each subagent reads its own template, so you don't paste it in. Use absolute paths. Give all five the same values:
   ```
   Read <abs path to template>. The text inside its fenced `prompt: |` block is
   your complete instructions: you are that reviewer. Placeholder values:
   [DESCRIPTION]: <what was built, plus volumes, roles/exposure and the test command if known>
   [PLAN_OR_REQUIREMENTS]: <requirements, or plan file path>
   [PROJECT_RULES]: <rules you learned from the user that no project file states, or "none">
   [REPO_PATH]: <repo>   [BASE_SHA]: <sha>   [HEAD_SHA]: <sha or WORKTREE>
   ```
3. Merge from the returned reports only. Do not re-read the diff:
   - Two findings with the same root cause become one row. Keep the highest severity and cite all IDs. Typical overlaps:
     - an IDOR (security) and a missing ownership test (tests)
     - an unbounded page size (performance and security)
     - an off-by-one (logic) and the test that misses it (tests)
     - a duplicated load method (architecture) and its extra query (performance)
   - Drop an "Outside my focus" line if another reviewer already reports it. Otherwise keep it under **Unverified**.
   - Overall verdict = the worst of the five.
4. Report in this shape:

   ```
   ## Full Review: <BASE>..<HEAD> | Verdict: PASS / FIX BEFORE MERGE / BLOCK
   ### Critical
   | ID(s) | Area | file:line | Problem | Fix |
   ### Important
   (same table)
   ### Minor
   (same table)
   ### Decisions Needed (from the architecture reviewer)
   ### Unverified (noticed outside a reviewer's focus)
   ### Test run
   <command and counts, from the test reviewer>
   ```
5. Act on it:
   - **Critical:** fix now. Security Criticals come first.
   - **Important:** fix before merge.
   - **Minor:** fix it or record it.
   - **Fix marked outside this change:** report it and ask. Do not widen the change on your own.
   - **Decisions Needed:** put them to the user. These are theirs to make.
   - Re-run only the reviewer(s) whose area the fix touched, on the fix range.
   - Push back with evidence where a reviewer is wrong (see superpowers:receiving-code-review).

## Common Mistakes

| Mistake | Fix |
|---|---|
| Dispatching the reviewers one after another | Send all five in one message. They are independent. |
| Merging by pasting five reports | Deduplicate and produce one table. The user wants one verdict. |
| Re-running all five after a one-line fix | Re-run only the affected reviewer(s), on the fix range. |
| Leaving out rules you learned from the user | Reviewers see project files, not your conversations. Pass them in `[PROJECT_RULES]`. |
