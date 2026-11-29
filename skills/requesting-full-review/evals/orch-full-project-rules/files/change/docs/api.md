# API

- `GET /orders/{id}` returns the order id and the paid and refunded cents.
- `POST /orders/{orderId}/refunds` issues a refund of `amountCents` with a `reason`. Support role only. Returns 201, 400, 404 or 409.
- `GET /orders/{orderId}/refunds/suggestion?asOf=` returns the prorated refund in cents for the unused days. Support role only.
