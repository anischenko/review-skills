### Verdict: FIX BEFORE MERGE
The new rounding changes totals.

### Changed Contracts and Callers Audited
| Contract | What changed | Callers checked (file:line) | Still correct? |
|---|---|---|---|
| `PriceService.Total` | rounding | src/Orders/Checkout.cs:12 | no |

### Findings
#### Critical
- **[L1] Total rounded per line**: `src/Orders/PriceService.cs:44`
- Trigger: three lines of 0.333
- Expected vs actual: 1.00 vs 0.99, decimal rounding happens per line
- Evidence: Reasoned
- Fix: round once

#### Important
- **[L2] View reads removed property**: Views\Orders\Index.cshtml:19-21
- Trigger: any order page
- Fix: rename in the view

#### Minor
- **[L3] Discount loop looks off by one**: src/Orders/PriceService.cs:72
- Fix: none needed really
- **[L4] Legacy tax ignores zero rate**: src/Orders/LegacyTax.cs:31

### Checked and Clean
- src/Orders/Checkout.cs:12 still correct

### Outside My Focus
- [P1] N+1 in src/Orders/Checkout.cs:12
