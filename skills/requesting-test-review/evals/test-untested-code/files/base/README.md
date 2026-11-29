# Velo Rentals

Pricing rules for the Velo Rentals bike hire desk.

Run the tests with `dotnet test Rentals.slnx`.

## Rules

- Daily rate: standard 18.00, electric 35.00, cargo 42.00.
- Peak season is July and August (1 July to 31 August inclusive): every rental
  day that falls in the peak season costs 20% more.
- Rentals of 7 days or more get 15% off the total.
- Loyalty members get 5% off the discounted total, but never more than 10.00.
- Prices are rounded to two decimals, halves away from zero.
- Cancellation refund: 100% of the price when cancelled 48 hours or more before
  the start, 50% from 24 hours up to (not including) 48 hours before, nothing
  inside 24 hours.
