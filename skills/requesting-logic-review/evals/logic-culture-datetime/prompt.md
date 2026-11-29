---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Please run a logic review of the last commit in this repository.

The commit reads the new tax column from supplier invoice files and adds an overdue report with the total outstanding amount (amount plus tax).

Requirements the change must meet: amounts and tax are read in the number format of the supplier that sent the file, whatever culture the server runs under; due dates are stored in UTC, and an invoice due today is not overdue until the following day.
