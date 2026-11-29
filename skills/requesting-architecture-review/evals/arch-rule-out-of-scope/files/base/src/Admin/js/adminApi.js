const csrf = () => document.querySelector('meta[name="csrf"]').content;

export async function request(path, options = {}) {
  const res = await fetch('/admin/api' + path, {
    ...options,
    headers: { 'Content-Type': 'application/json', 'X-CSRF': csrf(), ...(options.headers || {}) },
  });
  if (!res.ok) {
    showToast('Request failed: ' + res.status);
    throw new Error('request failed ' + res.status);
  }
  return res.json();
}

function showToast(text) {
  const el = document.querySelector('#toast');
  el.textContent = text;
  el.hidden = false;
}
