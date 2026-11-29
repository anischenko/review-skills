---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Please run a logic review of the last commit in this repository.

The commit makes the order export lighter on memory (rows are no longer collected into a list up front), adds an export of orders for a list of statuses, and adds a CSV export of pending orders that starts with a line giving the number of orders.

Requirements the change must meet: the date-range export still returns the matching orders as JSON; the status export returns the orders of every requested status; the pending export writes the count line and one CSV line per order, and records exactly one audit entry per exported order.
