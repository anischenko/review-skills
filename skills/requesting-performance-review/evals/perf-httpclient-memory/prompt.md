---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a performance review of the last commit.

The commit adds tax to the checkout quote endpoint of the Shop API (.NET 10, ASP.NET Core minimal API). The quote is requested every time a shopper opens or changes the cart, about 80 requests per second at peak and about 5 million a day, almost all with different delivery addresses. The tax rate comes from the external tax service for the shipping address, and the quote total is shown in the shopper's currency (EUR, GBP, USD or PLN). The API runs for weeks between deployments in a container with 1 GB of memory.

Requirements: the tax is rounded to 2 decimals, the same address always gets the same rate, and the quote must not wait for the tax service more than 5 seconds.
