const http = require('http');
const { players } = require('./data');
const { average, round1 } = require('./stats');

function sendJson(res, status, body) {
  res.writeHead(status, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(body));
}

const server = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://localhost');

  if (url.pathname === '/stats/average') {
    const points = players.map((p) => p.points);
    return sendJson(res, 200, { average: round1(average(points)) });
  }

  return sendJson(res, 404, { error: 'not found' });
});

if (require.main === module) {
  server.listen(3000);
}

module.exports = { server };
