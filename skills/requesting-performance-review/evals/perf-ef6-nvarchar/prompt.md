---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a performance review of the last commit.

The commit adds a public shipment tracking endpoint, `GET api/tracking/{number}`, to the Logistics web app (.NET Framework 4.8, Web API 2, EF6, SQL Server). Customers paste a tracking number on the public tracking page and see the status, the carrier name and the delivery date. The `Shipments` table holds about 85 million rows and the endpoint peaks at about 150 requests per second; the page must answer in under 200 ms at the 95th percentile.

Requirements: the lookup is by tracking number only, an unknown number returns 404, and the carrier name falls back to the carrier code when the carrier is not in the `Carriers` table.
