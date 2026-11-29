# Benchmark <version>

- Date: <YYYY-MM-DD>
- Old: <tag or commit>   New: <tag or commit>
- Reviewer model: <model id>   Runner: <claude plugin eval | skill-creator>, <CLI version>
- Cases: <n> (<n> clean), runs per case: <2>
- Weekly usage before / after: <x%> / <y%>

## Summary

| Reviewer | Recall old → new | False (major) old → new | Severity exact old → new | Tokens old → new | Time old → new |
|---|---|---|---|---|---|
| logic | | | | | |
| performance | | | | | |
| security | | | | | |
| architecture | | | | | |
| test | | | | | |
| core / full | | | | | |

Test reviewer Minor findings (must be 0): old <n>, new <n>.

## Verdict

<Better / no change / regression, by the rule in TESTING.md, in two or three
sentences. Name every metric that moved beyond noise.>

## Per case

| Case | Reviewer | Recall old | Recall new | False old | False new | Trap hits old | Trap hits new | Notes |
|---|---|---|---|---|---|---|---|---|

## Regressions and follow-ups

- <case: what changed, suspected cause, what was done>
