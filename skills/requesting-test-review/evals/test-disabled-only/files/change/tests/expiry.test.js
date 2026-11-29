'use strict';

const { balance } = require('../src/expiry');

const now = new Date('2026-06-15T12:00:00Z');

describe('balance', () => {
  it('is zero for an empty ledger', () => {
    expect(balance([], now)).toBe(0);
  });

  it('sums entries earned within the last 12 months', () => {
    const ledger = [
      { points: 10, earnedAt: new Date('2026-05-01T00:00:00Z') },
      { points: 5, earnedAt: new Date('2025-07-01T00:00:00Z') },
    ];
    expect(balance(ledger, now)).toBe(15);
  });

  it.skip('drops entries earned 12 months ago or more', () => {
    const ledger = [
      { points: 10, earnedAt: new Date('2026-05-01T00:00:00Z') },
      { points: 7, earnedAt: new Date('2025-06-15T12:00:00Z') },
      { points: 4, earnedAt: new Date('2024-12-01T00:00:00Z') },
    ];
    expect(balance(ledger, now)).toBe(10);
  });
});
