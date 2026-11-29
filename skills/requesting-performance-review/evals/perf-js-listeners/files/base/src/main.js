import { fetchOrders } from './api.js';
import { attachCustomerNames } from './customers.js';
import { renderOrders } from './orders-table.js';

const table = document.getElementById('orders');

async function load() {
  const orders = await attachCustomerNames(await fetchOrders());
  renderOrders(table, orders, (id) => console.log('selected', id));
}

load();
