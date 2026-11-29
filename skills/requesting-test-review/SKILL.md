---
name: requesting-test-review
description: Use when a change adds or modifies tests, or modifies behavior that tests should cover, and you need to know whether the tests would actually catch a regression, not just whether they pass
---

# Requesting Test Review

Dispatch a reviewer subagent with one question: if the behavior this change introduces were broken tomorrow, would a test fail?

**Core principle:** Passing tests prove nothing until each changed behavior maps to a test that would fail. The reviewer runs only the safe tests, checks each requirement and changed behavior against a test that would fail, mutates each changed condition, and flags tests that can't fail, are tautological, only verify mocks, are switched off, or lock in wrong behavior. For untested code it proposes the 3 to 5 tests that matter most.

Broader alternatives: **requesting-core-review** (logic, performance and architecture) and **requesting-full-review** (all five, chosen by what the change touches).

## How to Request

1. Get the range:
   ```bash
   BASE_SHA=$(git merge-base <base-branch> HEAD)   # or HEAD~1 for a single task
   HEAD_SHA=$(git rev-parse HEAD)                  # or WORKTREE for uncommitted changes
   ```
2. Dispatch a `general-purpose` subagent with the template in [test-reviewer.md](test-reviewer.md). Let it read the template instead of pasting it in. Use the absolute path of this skill's directory:
   ```
   Read <abs path>/requesting-test-review/test-reviewer.md. The text inside its
   fenced `prompt: |` block is your complete instructions: you are that reviewer.
   Placeholder values:
   [DESCRIPTION]: <what was built, plus the test command if not in project docs>
   [PLAN_OR_REQUIREMENTS]: <requirements, or plan file path>
   [PROJECT_RULES]: <rules you learned from the user that no project file states, or "none">
   [REPO_PATH]: <repo>   [BASE_SHA]: <sha>   [HEAD_SHA]: <sha or WORKTREE>
   ```
3. Act on the verdict:
   - **Critical:** write the missing or fixed test first. Watch it fail against the bug or a mutation, then pass.
   - **Important:** fix before merge.
   - **Pre-existing:** old gaps, not part of this change. Record them if useful.
   - **Reviewer is wrong:** push back with evidence (see superpowers:receiving-code-review).

## Common Mistakes

| Mistake | Fix |
|---|---|
| "All tests pass, so tests are fine" | Pass/fail says nothing about whether a test can fail. Read the Promise Check: only items marked proven are covered. |
| Fixing a weak test by loosening it further | Assert a concrete expected value computed by hand, not by production code. |
| Adding only unit tests with mocks for an auth or query bug | Add the integration or API-level test the reviewer asked for. |
| Leaving out rules you learned from the user | The reviewer sees project files, not your conversations. Pass them in `[PROJECT_RULES]`. |
