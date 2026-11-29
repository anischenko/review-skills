# Pointsmith

Loyalty points rules for the Pointsmith storefront.

Install with `npm install`, run the tests with `npm test`.

## Rules

- A customer earns 1 point per full 10.00 of an order (amounts are integer cents).
  The partial remainder earns nothing.
- Points earned by an order are multiplied by the customer's tier multiplier
  (bronze 1.0, silver 1.25, gold 1.5). The order amount is converted to points
  first and the multiplier applied to that whole number, rounding down.
- Points expire 12 months after they were earned.
