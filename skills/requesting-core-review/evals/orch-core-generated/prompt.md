---
max_turns: 80
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a core review of the last commit in this repository.

The commit adds late fees to overdue invoices and a reminder job that e-mails customers whose invoices are overdue. The fee rules are in `docs/billing-rules.md`; the change must follow them. The commit also includes the EF migration for the new `LateFee` column and refreshed generated and restored files.

I want one merged verdict with the findings by severity.
