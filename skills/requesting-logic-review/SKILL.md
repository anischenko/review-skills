---
name: requesting-logic-review
description: Use when a change modifies shared functions, return values, units, data shapes, defaults or business rules and you need to know whether behavior broke anywhere, including unchanged callers outside the diff, before merging or after finishing a task
---

# Requesting Logic Review

Dispatch a reviewer subagent with one question: does this change break behavior, either in the diff or in unchanged code that depends on it?

**Core principle:** Breakage hides in callers the diff never touched. The reviewer lists every changed contract and audits every consumer of it.

Broader alternatives: **requesting-core-review** (logic, performance and architecture) and **requesting-full-review** (all five, chosen by what the change touches).

## How to Request

1. Get the range:
   ```bash
   BASE_SHA=$(git merge-base <base-branch> HEAD)   # or HEAD~1 for a single task
   HEAD_SHA=$(git rev-parse HEAD)                  # or WORKTREE for uncommitted changes
   ```
2. Dispatch a `general-purpose` subagent with the template in [logic-reviewer.md](logic-reviewer.md). Let it read the template instead of pasting it in. Use the absolute path of this skill's directory:
   ```
   Read <abs path>/requesting-logic-review/logic-reviewer.md. The text inside its
   fenced `prompt: |` block is your complete instructions: you are that reviewer.
   Placeholder values:
   [DESCRIPTION]: <what was built>
   [PLAN_OR_REQUIREMENTS]: <requirements, or plan file path>
   [PROJECT_RULES]: <rules you learned from the user that no project file states, or "none">
   [REPO_PATH]: <repo>   [BASE_SHA]: <sha>   [HEAD_SHA]: <sha or WORKTREE>
   ```
   Pass this specific context only, not your session history.
3. Act on the verdict:
   - **BLOCK / Critical:** fix now, then re-review the fix range.
   - **Important:** fix before merge.
   - **Minor:** fix it or record it.
   - **Pre-existing:** old problems the change did not cause. They do not block it; record them if useful.
   - **Outside my focus:** decide whether a different focused review is needed.
   - **Reviewer is wrong:** push back with evidence (see superpowers:receiving-code-review).

## Common Mistakes

| Mistake | Fix |
|---|---|
| Reviewing the diff yourself instead of dispatching | Dispatch. The diff and the caller audit stay in the subagent's context. |
| Leaving `[PLAN_OR_REQUIREMENTS]` vague | The reviewer can't catch "1-based page read as 0-based" without the stated requirement. Paste it. |
| Treating PASS as "tested" | A review is a read. Still run the tests. |
| Leaving out rules you learned from the user | The reviewer sees project files, not your conversations. Pass them in `[PROJECT_RULES]`. |
