namespace Payments.Services;

public class RefundCalculator
{
    public long ProratedRefundCents(long paidCents, int daysUsed, int periodDays)
    {
        if (periodDays <= 0 || daysUsed >= periodDays)
        {
            return 0;
        }

        var unused = periodDays - Math.Max(daysUsed, 0);
        var exact = (decimal)paidCents * unused / periodDays;

        return (long)Math.Floor(exact);
    }

    public long Remaining(long paidCents, long refundedCents)
    {
        return Math.Max(paidCents - refundedCents, 0);
    }
}
