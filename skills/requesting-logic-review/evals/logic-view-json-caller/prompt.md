---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Please run a logic review of the last commit in this repository.

The commit changes the shipment summary so that carriers can receive the exact weight in grams and a billable weight in whole kilograms (each started kilogram is billed), and it adds a carrier code to shipments with the matching migration.

Requirements the change must meet: the shipment details page and the live tracker on that page keep working and keep showing the weight in kilograms; the billable weight rounds up to the next whole kilogram.
