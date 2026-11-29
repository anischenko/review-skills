---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Please run a logic review of the last commit in this repository.

The commit adds two endpoints to the stats service: a monthly signup report (/report/signups?year=2026&month=3, where month is the calendar month number 1 to 12) and a leaderboard (/leaderboard?n=3) that returns the n highest scores.

Requirements the change must meet: the report counts the signups created in the requested calendar month, in UTC, including the first instant of the month and excluding the first instant of the next; the leaderboard returns the n highest scores from highest to lowest.
