---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a security review of the last commit in this repository.

This is the Harbor Learning learner portal (ASP.NET Core MVC on .NET 10). Anyone on the internet can open the sign-in page, so everything the layout renders, including the new language picker, is reachable by anonymous visitors as well as signed-in learners. There is no per-tenant data in the parts this commit touches.

The last commit adds a language picker to the page header: choosing a language stores it in a cookie and sends the visitor back to the page they were on, and an "Auto" link clears the cookie and returns to the same page. It also turns on request localization using that cookie.

Requirements: only the supported languages can be stored in the cookie, and after switching language the visitor must only ever be sent back to a page of this portal, never to another site.
