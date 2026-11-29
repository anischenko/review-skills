---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

The shop keeps cancelled orders forever and the Orders table is getting large. We added a nightly clean-up that deletes cancelled orders older than 24 months (last commit), plus an index on the columns the clean-up filters on. Please run an architecture review of the last commit.

Requirements: the clean-up runs once a day, removes only cancelled orders older than 24 months, and must not touch data outside production. It should be built the way the rest of the solution builds scheduled work.
