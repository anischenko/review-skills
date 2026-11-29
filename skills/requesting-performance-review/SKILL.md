---
name: requesting-performance-review
description: Use when a change touches database or ORM queries, loops over collections, scheduled or batch jobs, hot request paths, caching, async or blocking I/O, or anything that may be slow, memory-hungry or degrade as data grows, before merging
---

# Requesting Performance Review

Dispatch a reviewer subagent with one question: will this change be slow, resource-hungry, or degrade as data grows, at production volumes?

**Core principle:** Grade cost × frequency × growth, not pattern names. An N+1 in a job that loops over every user is not "Minor", and generalist reviews routinely grade it that way. The reviewer traces every new cost point to its callers to find how often it runs and over how much data.

Broader alternatives: **requesting-core-review** (logic, performance and architecture) and **requesting-full-review** (all five, chosen by what the change touches).

## How to Request

1. Get the range:
   ```bash
   BASE_SHA=$(git merge-base <base-branch> HEAD)   # or HEAD~1 for a single task
   HEAD_SHA=$(git rev-parse HEAD)                  # or WORKTREE for uncommitted changes
   ```
2. Dispatch a `general-purpose` subagent with the template in [performance-reviewer.md](performance-reviewer.md). Let it read the template instead of pasting it in. Use the absolute path of this skill's directory:
   ```
   Read <abs path>/requesting-performance-review/performance-reviewer.md. The text
   inside its fenced `prompt: |` block is your complete instructions: you are that
   reviewer. Placeholder values:
   [DESCRIPTION]: <what was built, plus data volumes if known>
   [PLAN_OR_REQUIREMENTS]: <requirements, or plan file path>
   [PROJECT_RULES]: <rules you learned from the user that no project file states, or "none">
   [REPO_PATH]: <repo>   [BASE_SHA]: <sha>   [HEAD_SHA]: <sha or WORKTREE>
   ```
   If you know the data volumes (rows, users, request rate), include them, since severity depends on them.
3. Act on the verdict:
   - **BLOCK / Critical:** fix now, then re-review the fix range.
   - **Important:** fix before merge.
   - **Minor:** fix it or record it.
   - **Pre-existing:** old problems the change did not cause. They do not block it; record them if useful.
   - **Reviewer is wrong:** push back with evidence (see superpowers:receiving-code-review).

## Common Mistakes

| Mistake | Fix |
|---|---|
| Accepting a finding with no "Runs:" or "Grows with:" | Ask the reviewer for frequency and N. Without them the severity is a guess. |
| Fixing Minor micro-optimizations first | Fix unbounded growth on hot paths first. |
| Treating a review as a benchmark | For Critical hot-path findings, measure before and after. |
| Leaving out rules you learned from the user | The reviewer sees project files, not your conversations. Pass them in `[PROJECT_RULES]`. |
