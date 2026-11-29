---
name: requesting-security-review
description: Use when a change adds or modifies endpoints, handlers, authentication, authorization, sessions, tokens, permissions, input parsing, queries built from input, file or URL access, logging of user data, or public links, before merging
---

# Requesting Security Review

Dispatch a reviewer subagent with one question: what can an attacker do after this change that they could not do before?

**Core principle:** Start from the attacker, not the diff. The reviewer maps every entry point the change touches: who can reach it, what they control, and whether ownership is enforced. It then follows untrusted input to sinks and audits off-diff consumers of changed security values. Every Critical or Important finding comes with a concrete exploit.

Broader alternative: **requesting-full-review** (logic, performance, security, architecture and tests, chosen by what the change touches).

## How to Request

1. Get the range:
   ```bash
   BASE_SHA=$(git merge-base <base-branch> HEAD)   # or HEAD~1 for a single task
   HEAD_SHA=$(git rev-parse HEAD)                  # or WORKTREE for uncommitted changes
   ```
2. Dispatch a `general-purpose` subagent with the template in [security-reviewer.md](security-reviewer.md). Let it read the template instead of pasting it in. Use the absolute path of this skill's directory:
   ```
   Read <abs path>/requesting-security-review/security-reviewer.md. The text
   inside its fenced `prompt: |` block is your complete instructions: you are that
   reviewer. Placeholder values:
   [DESCRIPTION]: <what was built, plus roles, tenancy and exposure if known>
   [PLAN_OR_REQUIREMENTS]: <requirements, or plan file path>
   [PROJECT_RULES]: <rules you learned from the user that no project file states, or "none">
   [REPO_PATH]: <repo>   [BASE_SHA]: <sha>   [HEAD_SHA]: <sha or WORKTREE>
   ```
3. Act on the verdict:
   - **BLOCK / Critical:** fix now, then re-review the fix range.
   - **Important:** fix before merge.
   - **Minor:** hardening; fix it or record it.
   - **Pre-existing:** old problems the change did not cause. They do not block it; record them if useful.
   - **Reviewer is wrong:** push back with evidence (see superpowers:receiving-code-review).

## Common Mistakes

| Mistake | Fix |
|---|---|
| Accepting a Critical with no exploit | Ask for the request or payload. If there is none, it's a hardening note. |
| Fixing only the endpoint in the finding | Apply the fix (ownership filter, parameterization) at the shared layer every entry point uses. |
| Skipping because "it's internal" | Pass the exposure as context and let the reviewer grade it. Don't skip. |
| Leaving out rules you learned from the user | The reviewer sees project files, not your conversations. Pass them in `[PROJECT_RULES]`. |
