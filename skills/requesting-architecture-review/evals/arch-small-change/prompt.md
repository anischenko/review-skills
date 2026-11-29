---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Please run an architecture review of the last commit in this repo (a small Node shipping-quote service).

The commit makes free shipping apply at exactly 50.00 and above (previously it applied only above 50.00), pulls the subtotal and weight sums out into small helpers in the shipping calculator, and uses `domestic` when a quote has no region. It also adds a test and refreshes the browser bundle.
