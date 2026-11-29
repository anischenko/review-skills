const http = require('http');
const { players, signups } = require('./data');
const { average, round1 } = require('./stats');
const { signupsForMonth } = require('./report');
const { topScores } = require('./leaderboard');

function sendJson(res, status, body) {
  res.writeHead(status, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(body));
}

function intParam(url, name) {
  const raw = url.searchParams.get(name);
  if (raw == null) return null;
  return parseInt(raw, 10);
}

const server = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://localhost');

  if (url.pathname === '/stats/average') {
    const points = players.map((p) => p.points);
    return sendJson(res, 200, { average: round1(average(points)) });
  }

  if (url.pathname === '/report/signups') {
    const year = intParam(url, 'year');
    const month = intParam(url, 'month');
    if (year === null || month === null || Number.isNaN(year) || Number.isNaN(month) || month < 1 || month > 12) {
      return sendJson(res, 400, { error: 'year and month (1-12) are required' });
    }
    const rows = signupsForMonth(signups, year, month);
    return sendJson(res, 200, { year, month, count: rows.length });
  }

  if (url.pathname === '/leaderboard') {
    const n = intParam(url, 'n') ?? 3;
    return sendJson(res, 200, { top: topScores(players, n) });
  }

  return sendJson(res, 404, { error: 'not found' });
});

if (require.main === module) {
  server.listen(3000);
}

module.exports = { server };
