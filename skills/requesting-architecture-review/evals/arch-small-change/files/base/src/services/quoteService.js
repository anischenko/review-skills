const { shippingCents } = require('../pricing/shipping');
const quoteStore = require('../db/quoteStore');

async function createQuote(order) {
  const shipping = shippingCents(order);
  return quoteStore.insert({
    items: order.items,
    region: order.region,
    shippingCents: shipping,
    createdAt: new Date().toISOString(),
  });
}

async function getQuote(id) {
  return quoteStore.findById(id);
}

module.exports = { createQuote, getQuote };
