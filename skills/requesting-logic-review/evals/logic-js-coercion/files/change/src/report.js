const { monthRange } = require('./dates');

function signupsForMonth(signups, year, month) {
  const { start, end } = monthRange(year, month);
  return signups.filter((s) => {
    const created = new Date(s.createdAt);
    return created >= start && created < end;
  });
}

module.exports = { signupsForMonth };
