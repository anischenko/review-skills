function average(values) {
  const total = values.reduce((sum, v) => sum + v, 0);
  return total / values.length;
}

function round1(value) {
  return Math.round(value * 10) / 10;
}

module.exports = { average, round1 };
