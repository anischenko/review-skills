async function requestQuote(form) {
  const body = {
    items: JSON.parse(form.items.value),
    region: form.region.value || undefined,
  };
  const res = await fetch('/quotes', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  return res.json();
}

document.querySelector('#quote-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const quote = await requestQuote(e.target);
  document.querySelector('#result').textContent = (quote.shipping_cents / 100).toFixed(2);
});
