namespace ShopOrders.Services;

public record DiscountRule(int MinQuantity, decimal Percent);

public static class DiscountRules
{
    public const int MaxLinesPerOrder = 20;

    public static readonly DiscountRule[] All =
    {
        new(5, 0.03m),
        new(10, 0.05m),
        new(25, 0.10m)
    };

    public static decimal PercentFor(int quantity)
    {
        var percent = 0m;
        foreach (var rule in All)
        {
            if (quantity >= rule.MinQuantity)
            {
                percent = rule.Percent;
            }
        }
        return percent;
    }
}
