namespace Brewline.Cart;

public enum RedeemStatus
{
    Applied,
    NotYetValid,
    Expired,
    AlreadyUsed,
    BelowMinimum,
}

public sealed record RedeemResult(RedeemStatus Status, decimal Discount);
