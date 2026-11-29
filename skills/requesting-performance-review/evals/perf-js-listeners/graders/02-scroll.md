---
type: llm
focus: last_message
weight: 1
---

The report has a finding that the scroll handler reads layout (offsetTop/offsetHeight) and writes styles or classes for each of up to 3,000 rows in the same loop, forcing repeated layout on every scroll event.
