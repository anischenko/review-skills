---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a security review of the last commit in this repository.

This is Meadowlark Journal, a personal notes app (Blazor Web App on .NET 10, interactive server rendering, cookie sign-in). Each signed-in user owns their notes and must only ever read or change their own; the notes page and the edit page require sign-in. The new release notes page is deliberately public, so anonymous visitors can open it.

The last commit adds editing of a note's title and text, a preview under the edit form that shows the text with its line breaks, an "updated at" timestamp on notes, and a public "What is new" page listing the changes of the current version.

Requirements: a user can open and save only their own notes, text typed by users is always shown as plain text (only line breaks are added), and the public page shows fixed content that cannot be influenced by visitors.
