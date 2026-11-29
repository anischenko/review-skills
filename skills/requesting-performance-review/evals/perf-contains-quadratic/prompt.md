---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a performance review of the last commit.

The commit adds `POST /contacts/import` to the Contacts API (.NET 10, ASP.NET Core minimal API, EF Core, SQL Server). Sales operations upload a CSV (email, full name, company) and the endpoint adds the contacts that are not already in the database and creates companies that do not exist yet. Typical uploads have 120,000 to 200,000 rows and are made a few times a week from the admin UI, which waits for the response (the gateway times out after 100 seconds). The database holds about 600,000 contacts and 25,000 companies.

Requirements: emails are compared case-insensitively, rows from the blocked mail domains are skipped, a company name is matched case-insensitively and each company is created only once per upload.
