'use strict';

const { pointsForOrder } = require('../src/points');

describe('pointsForOrder', () => {
  it('awards one point per full 10.00', () => {
    expect(pointsForOrder(2500)).toBe(2);
  });

  it('ignores the partial remainder', () => {
    expect(pointsForOrder(1999)).toBe(1);
  });

  it('returns zero below the first full step', () => {
    expect(pointsForOrder(999)).toBe(0);
  });

  it('rejects negative and fractional amounts', () => {
    expect(() => pointsForOrder(-1)).toThrow(RangeError);
    expect(() => pointsForOrder(10.5)).toThrow(RangeError);
  });

  it.only('multiplies the whole points by the tier and rounds down', () => {
    expect(pointsForOrder(2500, 'gold')).toBe(3);
    expect(pointsForOrder(4000, 'silver')).toBe(5);
    expect(pointsForOrder(4000, 'bronze')).toBe(4);
  });

  it('applies the tier to whole points, not to the raw amount', () => {
    expect(pointsForOrder(999, 'gold')).toBe(0);
  });

  it('treats an unknown tier as bronze', () => {
    expect(pointsForOrder(4000, 'platinum')).toBe(4);
  });
});
