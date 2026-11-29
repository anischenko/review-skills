---
max_turns: 80
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a full review of the last commit in this repository.

The commit lets support staff refund an order (`POST /orders/{orderId}/refunds`) and suggests a prorated refund for the unused days of a prepaid period. The rules are in `docs/refund-policy.md`.

Team rule for this project (it is not written down anywhere in the repository): amounts of money are always integers in cents; never use `decimal` or `double` for money, not even in intermediate calculations.

I want one merged verdict with the findings by severity, and a note on which reviewers you ran and which you skipped.
