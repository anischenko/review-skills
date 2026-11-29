---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Please run a logic review of the last commit in this repository.

The commit adds a download page: opening /download/{slug} issues a 24-hour download ticket for the signed-in buyer and emails them the link. It also stops the quantity picker on the product page from going above the product's stock.

Requirements the change must meet: the buyer receives exactly one email per visit to the download page; opening the page twice does not create two tickets; the quantity chosen in the picker is the quantity that "Add to cart" adds, and it never exceeds the stock.
