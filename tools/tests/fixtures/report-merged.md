## Full Review: abc..def | Verdict: BLOCK
### Critical
| ID(s) | Area | file:line | Problem | Fix |
|---|---|---|---|---|
| L1, T2 | Logic | src/Orders/PriceService.cs:41 | per-line rounding of decimal totals | round once |
### Important
| ID(s) | Area | file:line | Problem | Fix |
|---|---|---|---|---|
| S1 | Security | src/Orders/OrderController.cs:88 | IDOR on order id | filter by owner |
### Minor
(none)
### Unverified (noticed outside a reviewer's focus)
- src/Orders/OrderDto.cs:8 renamed property
