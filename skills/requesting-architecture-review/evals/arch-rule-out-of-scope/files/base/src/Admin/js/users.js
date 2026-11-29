import { request } from './adminApi.js';

export async function loadUsers() {
  const users = await request('/users');
  document.querySelector('#users').innerHTML = users.map((u) => `<li>${u.email}</li>`).join('');
}
