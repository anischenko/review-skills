'use strict';

function pointsForOrder(amountCents) {
  if (!Number.isInteger(amountCents) || amountCents < 0) {
    throw new RangeError('amountCents must be a non-negative integer');
  }
  return Math.floor(amountCents / 1000);
}

function formatPoints(points) {
  const sign = points < 0 ? '-' : '';
  return sign + Math.abs(points).toLocaleString('en-US') + ' pts';
}

module.exports = { pointsForOrder, formatPoints };
