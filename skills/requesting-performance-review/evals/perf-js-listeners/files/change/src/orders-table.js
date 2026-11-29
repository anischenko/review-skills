export function renderOrders(table, orders, onSelect) {
  const body = table.querySelector('tbody');
  body.innerHTML = '';
  for (const order of orders) {
    const tr = document.createElement('tr');
    tr.dataset.id = order.id;
    tr.innerHTML =
      '<td>' + order.id + '</td>' +
      '<td>' + order.customerName + '</td>' +
      '<td>' + order.total.toFixed(2) + '</td>' +
      '<td>' + order.status + '</td>';
    tr.addEventListener('click', () => onSelect(order.id));
    body.appendChild(tr);
  }
}
