---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Please run a logic review of the last commit in this repository.

The commit adds customer tiers (Standard, Silver, Gold) and applies the tier multiplier when loyalty points are calculated, at checkout and on the receipt.

Requirements the change must meet: the points rules in docs/loyalty-rules.md; checkout and the receipt must show the same number of points for the same order and customer; receipts keep their culture-independent format.
