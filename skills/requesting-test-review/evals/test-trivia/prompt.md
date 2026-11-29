---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a test review of the last commit in this repository.

The commit adds slug generation to the Inkwell blog engine
(`SlugGenerator` and `SlugOptions`) with NUnit tests. The rules are in
`README.md`: lower-case ASCII letters and digits are kept, a few Latin letters
are transliterated, every other run of characters becomes one separator
(never at the start or the end), and the slug is cut to the maximum length
without a trailing separator. Run the tests with `dotnet test Inkwell.slnx`.

Tell me whether these tests would catch a regression in the slug rules.
