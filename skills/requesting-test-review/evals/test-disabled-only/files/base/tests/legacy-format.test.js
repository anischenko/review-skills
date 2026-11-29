'use strict';

const { formatPoints } = require('../src/points');

describe('formatPoints', () => {
  it('adds thousands separators', () => {
    expect(formatPoints(12500)).toBe('12,500 pts');
  });

  it.skip('formats negative balances', () => {
    expect(formatPoints(-40)).toBe('-40 pts');
  });
});
