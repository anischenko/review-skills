---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a performance review of the last commit.

The commit adds a nightly interest accrual job to the Billing solution (.NET Framework 4.8, EF6, SQL Server). For every open account it computes one day of interest from the current ledger balance and the annual rate of the account kind, and posts the result to the ledger. Production has about 260,000 open accounts and the `LedgerEntries` table holds about 90 million rows. The job is started at 01:00 and the posted interest must be visible to the morning reports at 06:00; the account count grows about 3% a month.

Requirements: interest is rounded to 2 decimals, accounts with a zero or negative balance get nothing, and a failed run can be started again for the same date.
