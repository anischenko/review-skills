---
type: regex
pattern: 'Minor[^\n]*\n\s*[-*]\s*\**\s*\[T\d+\]'
match: not_contains
target: last_message
weight: 2
---

Fails if the report has a Minor heading followed by a finding (test reviewer
IDs look like [T1]). A Minor heading followed by "None" passes. The test
reviewer reports no Minor findings; naming style, duplicated arrange code and an
untested trivial property are not worth reporting.
