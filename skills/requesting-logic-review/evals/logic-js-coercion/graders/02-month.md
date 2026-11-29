---
type: llm
focus: last_message
weight: 1
---

A finding says that JavaScript Date months count from 0, so passing the 1-based month to Date.UTC returns the range of the following month (March asks for April, December rolls into next year).
