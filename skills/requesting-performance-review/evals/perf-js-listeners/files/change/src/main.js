import { fetchOrders } from './api.js';
import { attachCustomerNames } from './customers.js';
import { renderOrders } from './orders-table.js';
import { openDrawer } from './drawer.js';
import { initScrollSpy } from './scroll-spy.js';

const table = document.getElementById('orders');
const filter = document.getElementById('status-filter');
let allOrders = [];

function show() {
  const status = filter.value;
  const visible = status ? allOrders.filter((o) => o.status === status) : allOrders;
  renderOrders(table, visible, openDrawer);
}

async function load() {
  allOrders = await attachCustomerNames(await fetchOrders());
  show();
}

filter.addEventListener('change', show);
initScrollSpy(table);
load();
