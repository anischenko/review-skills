---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a performance review of the last commit.

The commit adds an order detail drawer and a scroll highlight to the orders dashboard (plain browser JavaScript, ES modules, no framework). Clicking a row opens a drawer that shows the order's live status, refreshed every 5 seconds while it is open; Escape or the Close button hides it. While scrolling the table, the row under the top of the viewport is highlighted. Support agents keep the page open for a whole shift (8 hours), open the drawer 100 to 300 times a shift, and the table holds up to 3,000 orders. About 600 agents use it at the same time and the orders API serves them.

Requirements: the drawer shows the order that was clicked, the highlight follows the scroll position, and the status filter keeps working.
