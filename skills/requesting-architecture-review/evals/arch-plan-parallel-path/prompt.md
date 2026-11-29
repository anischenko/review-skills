---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

We are about to build seasonal collections for the Brightloaf shop. The implementation plan is in `docs/plans/seasonal-collections-plan.md` (the last commit). Please run an architecture review of the plan before we start building.

The feature must: let shoppers browse collections at `/collections/{slug}`, show discounted prices while a collection is active, and keep the listing cheap to serve during traffic spikes. It has to fit the way the solution is already structured.
