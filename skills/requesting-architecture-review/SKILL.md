---
name: requesting-architecture-review
description: Use when a change or plan adds modules, layers, services, project references, abstractions, data stores, jobs or queues, moves responsibility between components, or sets a pattern others will copy, and you need to know whether its structure fits the system, before building it or before merging. Also use whenever an architecture review, a design review, or a check of a change against written project rules (CLAUDE.md, AGENTS.md, .cursor/rules) is asked for.
---

# Requesting Architecture Review

Dispatch a reviewer subagent with one question: does the structure of this change or plan fit the system, or will it make the system harder to change?

**Core principle:** Structure is judged against how this system already works and against a concrete next change, not against general design taste. The reviewer also checks the added lines against the project's written rules and quotes each rule it finds broken.

For behavior, cost, security or test coverage, use **requesting-logic-review**, **requesting-performance-review**, **requesting-security-review** or **requesting-test-review**.

## How to Request

1. Pick the target:
   ```bash
   BASE_SHA=$(git merge-base <base-branch> HEAD)   # or HEAD~1 for a single task
   HEAD_SHA=$(git rev-parse HEAD)                  # WORKTREE for uncommitted changes, PLAN for a plan not built yet
   ```
   For a plan, set `BASE_SHA` to the commit it will land on and put the plan's file path in `[PLAN_OR_REQUIREMENTS]`.
2. Dispatch a `general-purpose` subagent with the template in [architecture-reviewer.md](architecture-reviewer.md). Let it read the template instead of pasting it in. Use the absolute path of this skill's directory:
   ```
   Read <abs path>/requesting-architecture-review/architecture-reviewer.md. The text
   inside its fenced `prompt: |` block is your complete instructions: you are that
   reviewer. Placeholder values:
   [DESCRIPTION]: <what was built or proposed, and why>
   [PLAN_OR_REQUIREMENTS]: <requirements, or plan file path>
   [PROJECT_RULES]: <architecture rules you know that no project file states, or "none">
   [REPO_PATH]: <repo>   [BASE_SHA]: <sha>   [HEAD_SHA]: <sha, WORKTREE or PLAN>
   ```
   Pass this specific context only, not your session history.
3. Act on the verdict:
   - **BLOCK / Critical:** change the design before more is built on it, then re-review the fix range or the changed plan steps.
   - **Important:** fix before merge or before building.
   - **Minor:** fix it or record it.
   - **Pre-existing:** old problems the change did not cause. They do not block it; record them if useful.
   - **Fix marked outside this change:** report it and ask. Do not widen the change on your own.
   - **Decisions Needed:** put them to the user. These are theirs to make.
   - **Outside my focus:** decide whether a different focused review is needed.
   - **Reviewer is wrong:** push back with evidence (see superpowers:receiving-code-review).

## Common Mistakes

| Mistake | Fix |
|---|---|
| Reviewing the design yourself instead of dispatching | Dispatch. You chose this design, and the reviewer has not. |
| Leaving out rules you learned from the user | The reviewer sees project files, not your conversations. Pass them in `[PROJECT_RULES]`. |
| Waiting until the code is finished | Review the plan. Structure costs least to change before it is built. |
| Treating PASS as "correct" | This review does not check behavior. Run a logic review and the tests too. |
