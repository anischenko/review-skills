namespace Loyalty;

public sealed class TierResolver
{
    public Tier Resolve(DateTime customerSince, DateTime today)
    {
        var months = ((today.Year - customerSince.Year) * 12) + today.Month - customerSince.Month;
        if (today.Day < customerSince.Day)
        {
            months--;
        }

        if (months >= 36)
        {
            return Tier.Gold;
        }

        return months >= 12 ? Tier.Silver : Tier.Standard;
    }
}
