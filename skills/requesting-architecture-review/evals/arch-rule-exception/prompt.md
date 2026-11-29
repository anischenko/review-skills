---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Please run an architecture review of the last commit. It counts product page views in memory and adds `GET /products/popular`, which returns the slugs of the five most viewed products since the process started.

Requirements: counting must be cheap and thread-safe, the popular list is allowed to reset on restart, and the code must follow the repository's written architecture rules.
