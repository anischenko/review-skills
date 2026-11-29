'use strict';

const EXPIRY_MONTHS = 12;

function expiryCutoff(now) {
  const cutoff = new Date(now.getTime());
  cutoff.setUTCMonth(cutoff.getUTCMonth() - EXPIRY_MONTHS);
  return cutoff;
}

function activeEntries(ledger, now) {
  const cutoff = expiryCutoff(now);
  return ledger.filter((entry) => entry.earnedAt > cutoff);
}

function balance(ledger, now) {
  return activeEntries(ledger, now).reduce((sum, entry) => sum + entry.points, 0);
}

module.exports = { expiryCutoff, activeEntries, balance };
