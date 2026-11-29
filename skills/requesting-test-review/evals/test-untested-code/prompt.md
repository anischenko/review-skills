---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a test review of the last commit in this repository.

The commit adds rental pricing and cancellation refunds for the Velo Rentals
bike hire desk (`RentalPricing`): a per-day price with a peak-season markup,
a discount for long rentals, a capped loyalty discount, and a refund that
depends on how early a booking is cancelled. The business rules are in
`README.md`. Run the tests with `dotnet test Rentals.slnx`.

Tell me whether the test suite protects this behavior.
