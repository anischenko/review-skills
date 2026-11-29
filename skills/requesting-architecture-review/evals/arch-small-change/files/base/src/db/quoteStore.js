const db = require('./index');

async function insert(quote) {
  const { rows } = await db.query(
    'insert into quotes (items, region, shipping_cents, created_at) values ($1, $2, $3, $4) returning *',
    [JSON.stringify(quote.items), quote.region, quote.shippingCents, quote.createdAt]
  );
  return rows[0];
}

async function findById(id) {
  const { rows } = await db.query('select * from quotes where id = $1', [id]);
  return rows[0] || null;
}

async function listRecent(limit) {
  const { rows } = await db.query('select * from quotes order by created_at desc limit $1', [limit]);
  return rows;
}

module.exports = { insert, findById, listRecent };
