---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a performance review of the last commit.

The commit adds a live readings page (`/live`) to the PlantMonitor app (.NET 10 Blazor Web App, interactive server render mode). The plant's data collector posts batches of about 400 sensor readings to `/ingest` every second; the page shows the latest value of each of the 4,000 sensors in a table and updates as batches arrive. Around 40 operators keep the page open on control-room screens all day, each with their own circuit.

Requirements: the table shows every sensor, ordered by sensor id; values on screen are never older than about 2 seconds; and the page must unsubscribe from the feed when the operator leaves it.
