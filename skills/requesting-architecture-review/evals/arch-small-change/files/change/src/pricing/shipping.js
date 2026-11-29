const { FREE_SHIPPING_FROM_CENTS, BASE_RATE_CENTS, PER_KG_CENTS, REGION_MULTIPLIER } = require('./rates');

function subtotalCents(items) {
  return items.reduce((sum, item) => sum + item.priceCents * item.qty, 0);
}

function totalWeightKg(items) {
  return items.reduce((sum, item) => sum + item.weightKg * item.qty, 0);
}

function shippingCents(order) {
  if (subtotalCents(order.items) >= FREE_SHIPPING_FROM_CENTS) return 0;

  const region = order.region == null ? 'domestic' : order.region;
  const base = BASE_RATE_CENTS + Math.ceil(totalWeightKg(order.items)) * PER_KG_CENTS;
  return Math.round(base * REGION_MULTIPLIER[region]);
}

module.exports = { shippingCents };
