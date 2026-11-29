namespace Brewline.Cart;

public static class CartTotals
{
    public static decimal Subtotal(IEnumerable<CartLine> lines)
    {
        return lines.Sum(l => l.UnitPrice * l.Quantity);
    }
}
