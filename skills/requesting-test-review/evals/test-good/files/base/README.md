# Brewline Cart

Cart totals and coupons for the Brewline coffee shop web store.

Run the tests with `dotnet test Brewline.slnx`.

## Coupon rules

- A coupon gives a percentage off the lines that are not already on sale.
- The discount never exceeds the maximum amount of the coupon.
- The eligible subtotal (non-sale lines) must reach the minimum of the coupon
  (the minimum itself is enough).
- A coupon works from its first day to its last day, both inclusive.
- A customer can redeem a coupon once. A redemption that is rejected does not
  use up the coupon.
- Discounts are rounded to two decimals, halves away from zero.
