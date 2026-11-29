export async function addToCart(productId) {
  const res = await fetch('/cart/items', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ productId }),
  });
  return res.ok;
}
