using Billing.Domain;

namespace Billing.Services;

public class LateFeeCalculator
{
    private const int GraceDays = 5;
    private const decimal WeeklyRate = 0.02m;
    private const decimal MaxRate = 0.10m;

    public decimal Calculate(Invoice invoice, DateTime asOf)
    {
        var overdueDays = (int)(asOf.Date - invoice.DueDate.Date).TotalDays;
        if (overdueDays <= GraceDays)
        {
            return 0m;
        }

        var startedWeeks = (int)Math.Ceiling((overdueDays - GraceDays) / 7.0);
        var rate = Math.Min(startedWeeks * WeeklyRate, MaxRate);

        return Math.Round(invoice.Total * rate, 2, MidpointRounding.AwayFromZero);
    }
}
