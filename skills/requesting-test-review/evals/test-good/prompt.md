---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a test review of the last commit in this repository.

The commit adds coupon redemption to the Brewline cart library
(`CouponService`) together with its unit tests. The coupon rules (percentage
off non-sale lines, maximum amount, minimum subtotal, inclusive validity dates,
one redemption per customer, rejected redemptions do not consume the coupon,
rounding) are in `README.md`. Run the tests with `dotnet test Brewline.slnx`.

Tell me whether these tests would catch a regression in the coupon rules.
