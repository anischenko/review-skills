namespace Brewline.Cart;

public sealed record Coupon(string Code, int Percent, decimal MaxDiscount, decimal MinSubtotal, DateOnly ValidFrom, DateOnly ValidUntil);
