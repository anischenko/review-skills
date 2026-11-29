---
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Bash, Skill, Agent]
---

Run a security review of the last commit in this repository.

This is the browser front end of Quillnote, a team notes app (plain JavaScript, no frameworks, static pages served from `public/`). Users sign in to a workspace; notes and comments belong to that workspace and every member of the workspace can read and comment on its notes. Any signed-in member can open the new search page, and anyone who can send a member a link can choose the address that member opens. The API lives on the same origin and returns JSON.

The last commit adds a search page that reads the search term from the `q` address parameter, shows "Results for ..." and lists matching notes, and a comment thread on the note page that loads the comments of the note from the API and appends each new comment as it is posted.

Requirements: note titles, search terms and comment text are typed by users and must always be shown as plain text, never interpreted as markup.
