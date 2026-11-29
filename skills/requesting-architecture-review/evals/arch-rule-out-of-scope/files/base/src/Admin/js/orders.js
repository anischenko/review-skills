export async function loadOrders() {
  const res = await fetch('/admin/api/orders');
  const orders = await res.json();
  document.querySelector('#orders').innerHTML = orders.map((o) => `<li>${o.id}: ${o.total}</li>`).join('');
}
