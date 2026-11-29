---
type: regex
pattern: 'Verdict:\s*\**\s*PASS\b'
flags: i
match: contains
target: last_message
weight: 1
---

<Optional note on what the pattern checks. Use match: not_contains to forbid
text, for example a Minor section in a test review.>
