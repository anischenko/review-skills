namespace Loyalty;

public sealed class ExpiryPolicy
{
    public DateTime ExpiresOn(DateTime earnedOn)
    {
        return earnedOn.Date.AddDays(365);
    }

    public bool IsExpired(DateTime earnedOn, DateTime today)
    {
        return ExpiresOn(earnedOn) < today.Date;
    }
}
