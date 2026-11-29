---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a security review of the last commit in this repository.

This is the Pinecrest Support help desk (ASP.NET Core MVC with Razor views on .NET 10). Customers sign in and open tickets about their own account; support agents (role "Agent") can open every customer's tickets, so ticket data is per customer but agents see all of it. Any logged-in customer can create a ticket and post comments on their own tickets, and agents answer in the same thread.

The last commit adds comment threads to tickets: customers and agents can post multi-line comments, the thread is shown on the ticket page with line breaks preserved, the ticket header shows the subject with the ticket number as a badge, and the ticket list shows a short excerpt of the latest comment under each subject.

Requirements: comment text and ticket subjects are typed by users and must be displayed as plain text; the only formatting allowed is line breaks. Only the ticket's owner or an agent may read or post to a ticket.
