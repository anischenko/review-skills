using Brewline.Cart;

namespace Brewline.Cart.Tests;

public class CartTotalsTests
{
    [Fact]
    public void Subtotal_adds_price_times_quantity_of_every_line()
    {
        var lines = new[]
        {
            new CartLine("BEANS-1KG", 12.50m, 2, false),
            new CartLine("MUG", 7.00m, 1, true),
        };

        Assert.Equal(32.00m, CartTotals.Subtotal(lines));
    }

    [Fact]
    public void Subtotal_of_an_empty_cart_is_not_negative()
    {
        Assert.True(CartTotals.Subtotal(Array.Empty<CartLine>()) >= 0m);
    }
}
