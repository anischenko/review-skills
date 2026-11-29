---
max_turns: 80
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a full review of the last commit in this repository.

The commit changes how loyalty points are calculated: customers now earn a tier multiplier (Silver and Gold) on the base points, and large orders earn a flat bonus. The rules are in `docs/loyalty-rules.md`; the change must follow them exactly. A new `TierResolver` decides the tier from the customer's start date.

Give me the merged verdict and the findings by severity, and say which of the individual reviewers you ran and which you skipped.
