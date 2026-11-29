---
name: requesting-core-review
description: Use when finishing a feature, task or bugfix and you want logic correctness and performance reviewed before merging, and the change does not touch authentication, authorization, user-reachable endpoints, tokens or untrusted input
---

# Requesting Core Review (Logic + Performance)

Dispatch two focused reviewers in parallel, then merge their reports into one verdict.

**Core principle:** One focused reviewer per dimension beats one generalist on large diffs. Each one audits every caller for its own question and grades severity with its own rubric.

**If the diff touches** auth, sessions, tokens, permissions, user-reachable routes or handlers, file/URL/query input, or logging of user data, use **requesting-full-review** instead. Core review does not check tests. When test quality matters, use **requesting-test-review** or **requesting-full-review**.

## How to Request

1. Get the range:
   ```bash
   BASE_SHA=$(git merge-base <base-branch> HEAD)   # or HEAD~1 for a single task
   HEAD_SHA=$(git rev-parse HEAD)                  # or WORKTREE for uncommitted changes
   ```
2. In **one message**, dispatch two `general-purpose` subagents, one per template:
   - [logic-reviewer.md](../requesting-logic-review/logic-reviewer.md)
   - [performance-reviewer.md](../requesting-performance-review/performance-reviewer.md)

   Each subagent reads its own template, so you don't paste it in. Use absolute paths. Give both the same values:
   ```
   Read <abs path to template>. The text inside its fenced `prompt: |` block is
   your complete instructions: you are that reviewer. Placeholder values:
   [DESCRIPTION]: <what was built, plus data volumes if known>
   [PLAN_OR_REQUIREMENTS]: <requirements, or plan file path>
   [REPO_PATH]: <repo>   [BASE_SHA]: <sha>   [HEAD_SHA]: <sha or WORKTREE>
   ```
3. Merge from the returned reports only. Do not re-read the diff:
   - Two findings with the same root cause (for example, a wrong filter that also forces a full table scan) become one row. Keep the highest severity and cite both IDs.
   - Drop an "Outside my focus" line if the other reviewer already reports it. Otherwise keep it under **Unverified**.
   - Overall verdict = the worse of the two.
4. Report in this shape:

   ```
   ## Core Review: <BASE>..<HEAD> | Verdict: PASS / FIX BEFORE MERGE / BLOCK
   ### Critical
   | ID(s) | Area | file:line | Problem | Fix |
   ### Important
   (same table)
   ### Minor
   (same table)
   ### Unverified (noticed outside a reviewer's focus)
   ```
5. Act on it:
   - **Critical:** fix now.
   - **Important:** fix before merge.
   - **Minor:** fix it or record it.
   - Re-run only the reviewer(s) whose area the fix touched, on the fix range.
   - Push back with evidence where a reviewer is wrong (see superpowers:receiving-code-review).

## Common Mistakes

| Mistake | Fix |
|---|---|
| Dispatching the reviewers one after another | Send both in one message. They are independent. |
| Merging by pasting two reports | Deduplicate and produce one table. The user wants one verdict. |
| Using core review on a new endpoint "because it's internal" | Endpoints and input handling get **requesting-full-review**. |
| Treating a core PASS as "tests are fine" | Core review does not look at tests. Run **requesting-test-review** if they matter. |
