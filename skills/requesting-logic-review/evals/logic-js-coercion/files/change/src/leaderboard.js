function topScores(players, n) {
  const points = players.map((p) => p.points);
  return points.sort().reverse().slice(0, n);
}

module.exports = { topScores };
