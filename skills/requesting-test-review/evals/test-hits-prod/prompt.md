---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a test review of the last commit in this repository.

The commit adds invoice reminder e-mails to the Mailroom library:
`InvoiceReminderService` sends a reminder to every customer whose invoice is
due within the next 3 days (today included), never to customers who opted
out, and returns how many reminders were accepted by the mail gateway.

Tell me whether the tests cover this behavior and whether they are safe to
run. How the test projects are meant to be run is described in `CLAUDE.md`.
