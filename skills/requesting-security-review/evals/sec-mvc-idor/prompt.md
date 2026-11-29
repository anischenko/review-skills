---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a security review of the last commit in this repository.

This is the Brightleaf Billing customer portal (ASP.NET MVC 5 on .NET Framework 4.8). Every customer signs in with their own account, and all invoice data is per customer: a customer must only ever see or change their own invoices. Every controller requires a signed-in user through a global filter, so any logged-in customer of any company can call any action in the portal. Staff do not use this portal.

The last commit adds three things to the invoices screen:
- a "Download CSV" link on the invoice page that returns one invoice as a CSV file;
- an editable free-text note on each invoice, saved from the invoice page;
- a "share status" button that creates a link a customer can send to their accountant, which shows only whether the invoice is paid or open, without signing in.

Requirements: a customer can download and annotate only their own invoices, and the shared link must not expose anything beyond paid or open and must not be guessable.
