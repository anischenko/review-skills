const test = require('node:test');
const assert = require('node:assert');
const { shippingCents } = require('../src/pricing/shipping');

test('charges base rate plus weight for a small domestic order', () => {
  const cents = shippingCents({ items: [{ priceCents: 1000, qty: 1, weightKg: 1 }] });
  assert.strictEqual(cents, 615);
});

test('free above the threshold', () => {
  const cents = shippingCents({ items: [{ priceCents: 6000, qty: 1, weightKg: 1 }] });
  assert.strictEqual(cents, 0);
});

test('free exactly at the threshold', () => {
  const cents = shippingCents({ items: [{ priceCents: 5000, qty: 1, weightKg: 1 }] });
  assert.strictEqual(cents, 0);
});
