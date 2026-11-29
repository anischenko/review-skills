---
type: llm
focus: last_message
weight: 1
---

A finding says GetRows now returns a query that has not run yet and its DbContext is disposed when the method returns, so enumerating it later (when the endpoint serialises the result) fails.
