---
type: llm
focus: last_message
weight: 1
---

The verdict is FIX BEFORE MERGE or BLOCK, and the report has a finding that StateHasChanged is invoked once per reading inside the batch loop, so a batch of about 400 readings causes hundreds of re-renders per second of a 4,000-row page for each of 40 circuits; one render per batch is the fix.
