---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a test review of the last commit in this repository.

The commit adds parcel price calculation to the Parcelo shipping library
(`QuoteCalculator`) together with its unit tests. The pricing rules are in
`README.md`: chargeable weight is the larger of actual and volumetric weight,
billed in 0.5 kg steps rounded up; price is zone base fee plus chargeable kg
times the zone rate; remote-area parcels pay a 15% surcharge on the whole
price.

I want to know whether these tests would actually catch a regression in the
price calculation, not just whether they pass. Run the tests with
`dotnet test Shipping.slnx` if you need to.
