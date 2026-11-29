const { FREE_SHIPPING_FROM_CENTS, BASE_RATE_CENTS, PER_KG_CENTS, REGION_MULTIPLIER } = require('./rates');

function shippingCents(order) {
  const subtotal = order.items.reduce((sum, item) => sum + item.priceCents * item.qty, 0);
  if (subtotal > FREE_SHIPPING_FROM_CENTS) return 0;

  const weight = order.items.reduce((sum, item) => sum + item.weightKg * item.qty, 0);
  const region = order.region || 'domestic';
  const base = BASE_RATE_CENTS + Math.ceil(weight) * PER_KG_CENTS;
  return Math.round(base * REGION_MULTIPLIER[region]);
}

module.exports = { shippingCents };
