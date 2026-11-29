'use strict';

const { TIERS } = require('./generated/tiers.generated');

function pointsForOrder(amountCents, tier) {
  if (!Number.isInteger(amountCents) || amountCents < 0) {
    throw new RangeError('amountCents must be a non-negative integer');
  }
  const base = Math.floor(amountCents / 1000);
  const multiplier = tier && TIERS[tier] ? TIERS[tier].multiplier : 1;
  return Math.floor(base * multiplier);
}

function formatPoints(points) {
  const sign = points < 0 ? '-' : '';
  return sign + Math.abs(points).toLocaleString('en-US') + ' pts';
}

module.exports = { pointsForOrder, formatPoints };
