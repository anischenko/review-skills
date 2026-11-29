import { fetchOrder } from './api.js';

const drawer = document.getElementById('drawer');

export function openDrawer(orderId) {
  drawer.hidden = false;

  const refresh = async () => {
    const order = await fetchOrder(orderId);
    drawer.querySelector('.title').textContent = 'Order ' + order.id;
    drawer.querySelector('.status').textContent = order.status;
    drawer.querySelector('.total').textContent = order.total.toFixed(2);
  };

  refresh();
  setInterval(refresh, 5000);

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeDrawer();
  });
}

export function closeDrawer() {
  drawer.hidden = true;
}

drawer.querySelector('.close').addEventListener('click', closeDrawer);
