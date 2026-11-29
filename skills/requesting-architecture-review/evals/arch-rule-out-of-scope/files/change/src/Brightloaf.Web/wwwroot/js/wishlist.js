export async function addToWishlist(productId, email) {
  const res = await fetch(`/wishlist/${productId}?email=${encodeURIComponent(email)}`, { method: 'POST' });
  return res.ok;
}

export async function loadWishlist(email) {
  const res = await fetch(`/wishlist?email=${encodeURIComponent(email)}`);
  return res.json();
}
