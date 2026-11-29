namespace Loyalty.Points;

public static class LoyaltyCalculator
{
    public static int PointsFor(decimal total, Tier tier)
    {
        var wholeUnits = (int)total;
        var multiplier = tier switch
        {
            Tier.Silver => 1.25m,
            Tier.Gold => 1.5m,
            _ => 1m
        };
        return (int)(wholeUnits * multiplier);
    }
}
