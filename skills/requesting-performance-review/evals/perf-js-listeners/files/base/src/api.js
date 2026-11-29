export async function fetchOrders() {
  const res = await fetch('/api/orders?limit=3000');
  if (!res.ok) throw new Error('orders failed: ' + res.status);
  return res.json();
}

export async function fetchOrder(id) {
  const res = await fetch('/api/orders/' + encodeURIComponent(id));
  if (!res.ok) throw new Error('order failed: ' + res.status);
  return res.json();
}

export async function fetchCustomers() {
  const res = await fetch('/api/customers?limit=40');
  return res.json();
}
