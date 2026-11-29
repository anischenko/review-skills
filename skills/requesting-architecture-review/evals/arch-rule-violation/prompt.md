---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Please run an architecture review of the last commit. It adds a stock-level endpoint, `GET /products/{id}/stock`, that returns the current stock count of one product, or 404 when the product does not exist.

Requirements: the endpoint is read-only, returns `{ id, stock }`, and follows the conventions written down for this repository.
