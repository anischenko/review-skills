---
max_turns: 80
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a core review of the last commit in this repository.

The commit adds a "Products to reorder" page for purchasing staff. For each product whose target stock level is above what is on hand plus on order, it suggests a quantity to order. Requirements: the suggestion is the target level minus (on hand plus on order), never negative, and rounded up to full packs (a pack size of 0 means the product is sold singly). The project conventions are in `CLAUDE.md`.

I want one merged verdict with the findings by severity.
