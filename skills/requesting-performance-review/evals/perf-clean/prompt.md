---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a performance review of the last commit.

The commit adds a paged order history endpoint, `GET /customers/{customerId}/orders?page=n`, to the ShopOrders API (.NET 10, ASP.NET Core minimal API, EF Core, SQL Server). Each order line shows the product name and a quantity discount (3% from 5 items, 5% from 10, 10% from 25). The `Orders` table holds about 30 million rows and `OrderLines` about 120 million; the endpoint gets about 200 requests per second, a typical customer has fewer than 500 orders, and checkout validation limits an order to 20 lines. The page must answer in under 150 ms at the 95th percentile.

Requirements: newest orders first, 25 per page, discounts applied per line, and an unknown product shows as "unknown".
