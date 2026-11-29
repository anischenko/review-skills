namespace Loyalty;

public sealed class PointsCalculator
{
    private const decimal LargeOrderThreshold = 100.00m;
    private const int LargeOrderBonus = 10;

    public int Calculate(OrderSummary order, Tier tier)
    {
        if (order.Total <= 0m)
        {
            return 0;
        }

        var basePoints = (int)Math.Floor(order.Total);
        var earned = (int)Math.Floor(basePoints * Multiplier(tier));
        var bonus = order.Total > LargeOrderThreshold ? LargeOrderBonus : 0;

        return earned + bonus;
    }

    private static decimal Multiplier(Tier tier) => tier switch
    {
        Tier.Gold => 1.5m,
        Tier.Silver => 1.25m,
        _ => 1m
    };
}
