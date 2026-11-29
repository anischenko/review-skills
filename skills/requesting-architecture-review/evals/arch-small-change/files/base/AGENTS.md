# ParcelQuote

Small Node service that prices parcel shipping quotes.

Layers, from the outside in:

- `src/routes/*` parse the request and call a service. Nothing else.
- `src/services/*` orchestrate: call pricing, call the store.
- `src/pricing/*` pure functions, no I/O, amounts in integer cents.
- `src/db/*` the only place that talks to the database.
- `public/src/*` browser code; `public/dist` is built output, never edited by hand.
