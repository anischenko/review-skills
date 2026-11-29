# Parcelo Shipping

Small library that prices parcels for the Parcelo checkout.

Run the tests with `dotnet test Shipping.slnx`.

## Pricing rules

- Chargeable weight is the larger of the actual weight and the volumetric
  weight (length x width x height in cm, divided by 5000).
- Chargeable weight is billed in steps of 0.5 kg, always rounded up.
- Price = zone base fee + chargeable kg x zone rate per kg.
- Parcels going to a remote-area address pay a 15% surcharge on the whole price.
- Prices are rounded to two decimals.
