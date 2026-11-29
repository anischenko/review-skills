namespace Brewline.Cart;

public sealed class CouponService
{
    private readonly IRedemptionStore _store;

    public CouponService(IRedemptionStore store)
    {
        _store = store;
    }

    public RedeemResult Redeem(Coupon coupon, IReadOnlyList<CartLine> cart, string customerId, DateOnly today)
    {
        if (today < coupon.ValidFrom)
        {
            return new RedeemResult(RedeemStatus.NotYetValid, 0m);
        }

        if (today > coupon.ValidUntil)
        {
            return new RedeemResult(RedeemStatus.Expired, 0m);
        }

        if (_store.HasRedeemed(customerId, coupon.Code))
        {
            return new RedeemResult(RedeemStatus.AlreadyUsed, 0m);
        }

        var eligible = CartTotals.Subtotal(cart.Where(l => !l.OnSale));
        if (eligible < coupon.MinSubtotal)
        {
            return new RedeemResult(RedeemStatus.BelowMinimum, 0m);
        }

        var raw = eligible * coupon.Percent / 100m;
        var discount = Math.Round(Math.Min(raw, coupon.MaxDiscount), 2, MidpointRounding.AwayFromZero);

        _store.Record(customerId, coupon.Code);
        return new RedeemResult(RedeemStatus.Applied, discount);
    }
}
