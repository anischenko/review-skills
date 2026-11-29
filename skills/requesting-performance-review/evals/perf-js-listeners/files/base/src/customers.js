import { fetchCustomers } from './api.js';

export async function attachCustomerNames(orders) {
  const customers = await fetchCustomers();
  return orders.map((o) => {
    const c = customers.find((x) => x.id === o.customerId);
    return { ...o, customerName: c ? c.name : 'unknown' };
  });
}
