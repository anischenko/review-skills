---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a test review of the last commit in this repository.

The commit adds two loyalty rules to Pointsmith: orders earn points multiplied
by the customer's tier (bronze, silver, gold), and points expire 12 months
after they were earned. The rules are in `README.md`. Tests are run with
`npm test` (Jest); dependencies are not installed in this checkout, so you
may not be able to run them.

Tell me whether the test suite would really catch a regression in these rules.
