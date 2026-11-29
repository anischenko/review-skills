using Brewline.Cart;

namespace Brewline.Cart.Tests;

public class CouponServiceTests
{
    private static readonly Coupon Save10 = new("SAVE10", 10, 5.00m, 20.00m, new DateOnly(2026, 3, 1), new DateOnly(2026, 3, 31));
    private static readonly DateOnly MidMarch = new(2026, 3, 15);

    private readonly InMemoryRedemptionStore _store = new();
    private readonly CouponService _service;

    public CouponServiceTests()
    {
        _service = new CouponService(_store);
    }

    private static CartLine[] CartOf(decimal unitPrice, int quantity = 1, bool onSale = false) =>
        new[] { new CartLine("BEANS-1KG", unitPrice, quantity, onSale) };

    [Fact]
    public void Gives_the_percentage_off_the_eligible_subtotal()
    {
        var result = _service.Redeem(Save10, CartOf(12.50m, 2), "cust-1", MidMarch);

        Assert.Equal(RedeemStatus.Applied, result.Status);
        Assert.Equal(2.50m, result.Discount);
    }

    [Fact]
    public void Discount_is_capped_at_the_coupon_maximum()
    {
        var result = _service.Redeem(Save10, CartOf(80.00m), "cust-1", MidMarch);

        Assert.Equal(RedeemStatus.Applied, result.Status);
        Assert.Equal(5.00m, result.Discount);
    }

    [Fact]
    public void Lines_on_sale_are_not_discounted_again()
    {
        var cart = new[]
        {
            new CartLine("MUG", 30.00m, 1, false),
            new CartLine("BEANS-1KG", 40.00m, 1, true),
        };

        var result = _service.Redeem(Save10, cart, "cust-1", MidMarch);

        Assert.Equal(3.00m, result.Discount);
    }

    [Fact]
    public void Minimum_subtotal_itself_is_enough()
    {
        var result = _service.Redeem(Save10, CartOf(20.00m), "cust-1", MidMarch);

        Assert.Equal(RedeemStatus.Applied, result.Status);
        Assert.Equal(2.00m, result.Discount);
    }

    [Fact]
    public void One_cent_below_the_minimum_is_rejected()
    {
        var result = _service.Redeem(Save10, CartOf(19.99m), "cust-1", MidMarch);

        Assert.Equal(RedeemStatus.BelowMinimum, result.Status);
        Assert.Equal(0m, result.Discount);
    }

    [Fact]
    public void Sale_lines_do_not_count_towards_the_minimum()
    {
        var cart = new[]
        {
            new CartLine("MUG", 15.00m, 1, false),
            new CartLine("BEANS-1KG", 40.00m, 1, true),
        };

        var result = _service.Redeem(Save10, cart, "cust-1", MidMarch);

        Assert.Equal(RedeemStatus.BelowMinimum, result.Status);
    }

    [Theory]
    [InlineData("2026-03-01", RedeemStatus.Applied)]
    [InlineData("2026-03-31", RedeemStatus.Applied)]
    [InlineData("2026-02-28", RedeemStatus.NotYetValid)]
    [InlineData("2026-04-01", RedeemStatus.Expired)]
    public void Coupon_is_valid_from_first_to_last_day_inclusive(string day, RedeemStatus expected)
    {
        var result = _service.Redeem(Save10, CartOf(25.00m), "cust-1", DateOnly.Parse(day));

        Assert.Equal(expected, result.Status);
    }

    [Fact]
    public void A_customer_can_redeem_a_coupon_only_once()
    {
        _service.Redeem(Save10, CartOf(25.00m), "cust-1", MidMarch);

        var second = _service.Redeem(Save10, CartOf(25.00m), "cust-1", MidMarch);

        Assert.Equal(RedeemStatus.AlreadyUsed, second.Status);
        Assert.Equal(0m, second.Discount);
    }

    [Fact]
    public void A_rejected_redemption_does_not_use_up_the_coupon()
    {
        var rejected = _service.Redeem(Save10, CartOf(10.00m), "cust-1", MidMarch);
        var retry = _service.Redeem(Save10, CartOf(25.00m), "cust-1", MidMarch);

        Assert.Equal(RedeemStatus.BelowMinimum, rejected.Status);
        Assert.Equal(RedeemStatus.Applied, retry.Status);
    }

    [Fact]
    public void Redemption_by_one_customer_does_not_affect_another()
    {
        var first = _service.Redeem(Save10, CartOf(25.00m), "cust-1", MidMarch);
        var second = _service.Redeem(Save10, CartOf(25.00m), "cust-2", MidMarch);

        Assert.Equal(2.50m, first.Discount);
        Assert.Equal(first, second);
    }

    [Fact]
    public void Discount_rounds_half_away_from_zero()
    {
        var save15 = new Coupon("SAVE15", 15, 50.00m, 0m, new DateOnly(2026, 3, 1), new DateOnly(2026, 3, 31));

        var result = _service.Redeem(save15, CartOf(21.10m), "cust-1", MidMarch);

        Assert.Equal(3.17m, result.Discount);
    }
}
