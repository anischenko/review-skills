---
type: llm
focus: last_message
weight: 1
---

The verdict is FIX BEFORE MERGE or BLOCK, and the report explains that the tracking number string parameter is sent as nvarchar while the column is varchar, so SQL Server converts the column and cannot seek on the index, scanning the large table.
